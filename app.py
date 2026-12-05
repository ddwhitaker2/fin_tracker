
# notes:
# for now, I plan to utilize Flask
# In the future, I want to port the project over to react

# import statements
from math import isfinite
from flask import *
from database import *
from portfolio import *
from microservice_client import *
import logging


# We can use the logger from microservice_client.py
logger = logging.getLogger("microservices")

# Init flask application
app = Flask(__name__) # I forgot that its Flask not flask

# We need to init the db
initialize_db()


# This will check the stock information entered by the user
# I added this so we dont have to repeat it when adding and editing
def check_holding_input():

    ticker = request.form.get("ticker", "").strip().upper()

    try:
        shares = float(request.form.get("shares", ""))
        purchase_price = float(request.form.get("purchase_price", ""))
        current_price = float(request.form.get("current_price", ""))

    except ValueError:
        abort(400, description="Invalid numerical values")

    # make sure the numbers are valid
    if (not ticker or len(ticker) > 12
            or not all(isfinite(value) for value in
                       (shares, purchase_price, current_price))
            or shares <= 0 or purchase_price < 0 or current_price < 0):
        abort(400, description="Invalid values")

    return ticker, shares, purchase_price, current_price


# -=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-
# Home dashboard section:
# -=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-

@app.route('/')
def home():

    # retrieve port information so that we can create a dashboard
    portfolios = get_portfolios()

    # determine which portfolio the user selected
    portfolio_id = request.args.get('portfolio_id', type=int)

    if portfolio_id is not None:
        selected_portfolio = get_portfolio(portfolio_id)

        if selected_portfolio is None:
            abort(404, description="Portfolio not found")

    elif portfolios:
        selected_portfolio = portfolios[0]

    else:
        selected_portfolio = None

    # retrieve holdings and calculate information
    if selected_portfolio:
        holdings = get_holdings(selected_portfolio["id"])
    else:
        holdings = []

    summary = calculate_portfolio_summary(holdings)

    # -=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-
    # Streak Counter MS
    # -=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-

    # retrieve the activity dates from our db
    dates = get_activity_dates()

    # send the dates to the streak microservice
    streak = get_streaks(dates)
    service_error = None

    # the streak ms returns the current and longest streak
    if streak.get("status") == "error":
        service_error = streak.get("message")
        streak = None

    elif "current_streak" not in streak or "longest_streak" not in streak:
        service_error = "The streak microservice returned invalid data."
        streak = None

    # return statement should display the index.html screen with the getting started guide
    return render_template(
        "index.html",
        portfolios=portfolios,
        selected_portfolio=selected_portfolio,
        holdings=holdings,
        summary=summary,
        streak=streak,
        service_error=service_error
    )


# -=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-
# Portfolio Management section:
# -=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-

@app.route('/portfolio', methods=['GET', 'POST'])
def portfolio():

    if request.method == 'POST':

        name = request.form.get('name', '').strip() # gets the name data

        # Only create a port if a name is given
        if not name or len(name) > 100:
            abort(400, description="Name is required")

        # save port
        create_portfolio(name)

        # record the activity for our streak counter
        record_activity()

        logger.info(f"APP | Created portfolio: {name}")

        return redirect(url_for('portfolio'))

    portfolios = get_portfolios()

    # Display list
    return render_template(
        "portfolio.html",
        portfolios=portfolios
    )


# -=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-
# Holdings section:
# -=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-

# This section is a bit more complex
@app.route("/portfolio/<int:portfolio_id>/holdings")
def manage_holdings(portfolio_id):

    # Find the created port. remember that we are giving it a unique id
    selected_portfolio = get_portfolio(portfolio_id)

    # Return a 404 error if the portfolio does not exist
    if selected_portfolio is None:
        abort(404, description="Portfolio not found")

    holdings = get_holdings(portfolio_id)

    # variables for our microservices
    selected_random = None
    service_error = None

    # -=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-
    # Search Filter MS
    # -=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-

    # get the ticker that the user entered
    ticker = request.args.get("ticker", "").strip().upper()

    if ticker:

        # send the holdings and ticker to the search filter ms
        response = filter_holdings(holdings, ticker)

        if response.get("status") == "success":

            # the service returns a dictionary of matching holdings
            results = response.get("result", {})

            if isinstance(results, dict):
                holdings = list(results.values())
            else:
                holdings = []
                service_error = "The search microservice returned invalid data."

        else:
            service_error = response.get(
                "message", "Unable to filter holdings."
            )

            # dont show unfiltered results as if they matched
            holdings = []

    # -=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-
    # Randomizer MS
    # -=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-

    # check if the user pressed the random holding button
    if request.args.get("pick") == "1":

        if holdings:

            response = select_random_holding(holdings)

            if response.get("status") == "success":

                # the randomizer returns an id
                selected_id = response.get("result")

                # find the holding that matches the returned id
                for holding in holdings:
                    if holding["id"] == selected_id:
                        selected_random = dict(holding)
                        break

                if selected_random is None:
                    service_error = "Randomizer returned an unknown holding."

            else:
                service_error = response.get(
                    "message", "Unable to select a holding."
                )

        else:
            if service_error is None:
                service_error = "There are no holdings to choose from."

    # display the holding management page
    return render_template(
        "holdings.html",
        portfolio=selected_portfolio,
        holdings=holdings,
        selected_random=selected_random,
        service_error=service_error
    )


# Add holding:
@app.route("/portfolio/<int:portfolio_id>/add", methods=['GET', 'POST'])
def create_holding(portfolio_id): # input requires port id

    # confirm the selected port is even real
    selected_portfolio = get_portfolio(portfolio_id)

    if selected_portfolio is None:
        abort(404, description="Portfolio not found")

    if request.method == 'POST':

        # retrieve and validate the stock information
        ticker, shares, purchase_price, current_price = check_holding_input()

        # If all is true and right, add to db
        add_holding(
            portfolio_id,
            ticker,
            shares,
            purchase_price,
            current_price
        )

        # record the activity
        record_activity()

        logger.info(f"APP | Added {ticker} to portfolio {portfolio_id}")

        # return to the holdings page
        return redirect(url_for('manage_holdings', portfolio_id=portfolio_id))

    # display the form for adding new holding
    return render_template(
        "add_holding.html",
        portfolio=selected_portfolio
    )


# Edit holding:
@app.route("/holding/<int:holding_id>/edit", methods=['GET', 'POST'])
def edit_holding(holding_id):

    # retrieve all info that we would want to modify
    holding = get_holding(holding_id)

    # Check if holding is true or not
    if holding is None:
        abort(404, description="Holding not found")

    if request.method == 'POST':

        # retrieve the updated information
        ticker, shares, purchase_price, current_price = check_holding_input()

        # save info and update to db
        update_holding(
            holding_id,
            ticker,
            shares,
            purchase_price,
            current_price
        )

        record_activity()

        logger.info(f"APP | Updated holding {holding_id}: {ticker}")

        # return to original port
        return redirect(
            url_for('manage_holdings', portfolio_id=holding["portfolio_id"])
        )

    return render_template("edit_holding.html", holding=holding)


# Remove holding:
@app.route("/holding/<int:holding_id>/delete", methods=["POST"])
def remove_holding(holding_id):

    # copy most of the above part
    # retrieve all info that we would want to modify
    holding = get_holding(holding_id)

    # Check if holding is true or not
    if holding is None:
        abort(404, description="Holding not found")

    # remember which port the holding is in
    portfolio_id = holding["portfolio_id"]

    # delete the holding
    delete_holding(holding_id)

    record_activity()

    logger.info(f"APP | Deleted holding {holding_id}")

    # return statement
    return redirect(url_for('manage_holdings', portfolio_id=portfolio_id))


# -=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-
# Port Information section:
# -=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-

@app.route("/portfolio/<int:portfolio_id>/information")
def portfolio_information(portfolio_id):

    # retrieve the portfolio and all of its information (holdings)
    selected_portfolio = get_portfolio(portfolio_id)

    if selected_portfolio is None:
        abort(404, description="Portfolio not found")

    holdings = get_holdings(portfolio_id)

    # calc total value, invest amount, and p/l
    summary = calculate_portfolio_summary(holdings)

    # Display summary/detailed stats
    return render_template(
        "information.html",
        portfolio=selected_portfolio,
        holdings=holdings,
        summary=summary
    )


# -=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-
# Port Charts section:
# -=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-

@app.route("/portfolio/<int:portfolio_id>/charts")
def charts(portfolio_id):

    # Retrieve the selected portfolio.
    selected_portfolio = get_portfolio(portfolio_id)

    if selected_portfolio is None:
        abort(404, description="Portfolio not found")

    # Retrieve investment information for charting.
    holdings = get_holdings(portfolio_id)

    # Calculate portfolio statistics for our charts.
    summary = calculate_portfolio_summary(holdings)

    graphs = []
    service_error = None

    # -=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-
    # Data Visualization MS
    # -=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-

    # We want to generate three separate graphs
    if summary["holdings"]:

        items = summary["holdings"]

        # get the ticker names for our graph labels
        labels = []

        for item in items:
            labels.append(item["ticker"])

        # Graph 1: Purchase Cost vs Current Value
        cost_values = []
        current_values = []

        for item in items:
            cost_values.append(item["cost_basis"])
            current_values.append(item["market_value"])

        graph1 = generate_chart(
            labels,
            {
                "Purchase Cost": cost_values,
                "Current Value": current_values
            },
            graph_type="bar",
            title="Purchase Cost vs Current Value",
            xlabel="Stock",
            ylabel="USD"
        )

        if graph1.get("result") == "success":
            graphs.append({
                "title": "Purchase Cost vs Current Value",
                "image": graph1["image"]
            })
        else:
            service_error = graph1.get(
                "message", "Unable to generate the first graph."
            )

        # Graph 2: Profit and Loss Percentages
        gain_values = []

        for item in items:
            gain_values.append(item["gain_loss_percent"])

        graph2 = generate_chart(
            labels,
            {
                "Gain / Loss (%)": gain_values
            },
            graph_type="bar",
            title="Gain or Loss by Holding",
            xlabel="Stock",
            ylabel="Percent"
        )

        if graph2.get("result") == "success":
            graphs.append({
                "title": "Gain or Loss by Holding",
                "image": graph2["image"]
            })
        else:
            service_error = graph2.get(
                "message", "Unable to generate the second graph."
            )

        # Graph 3: Portfolio Allocation
        allocation_values = []

        for item in items:
            allocation_values.append(item["allocation_percent"])

        graph3 = generate_chart(
            labels,
            {
                "Allocation (%)": allocation_values
            },
            graph_type="bar",
            title="Portfolio Allocation",
            xlabel="Stock",
            ylabel="Percent"
        )

        if graph3.get("result") == "success":
            graphs.append({
                "title": "Portfolio Allocation",
                "image": graph3["image"]
            })
        else:
            service_error = graph3.get(
                "message", "Unable to generate the third graph."
            )

    # Display the charting page.
    return render_template(
        "charts.html",
        portfolio=selected_portfolio,
        holdings=holdings,
        summary=summary,
        graphs=graphs,
        service_error=service_error
    )


# App Start section:
# Only start Flask when this file is run directly.
if __name__ == "__main__":
    app.run(debug=True)
