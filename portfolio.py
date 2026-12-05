# This file handles all the calculations for our portfolios.
# We need to calculate how much was invested, the current value,
# and how much money each holding has gained or lost.


def calculate_portfolio_summary(holdings):

    # Set our starting values to zero.
    total_invested = 0
    total_value = 0
    holding_info = []

    # Go through each holding in the selected portfolio.
    for holding in holdings:

        # Calculate how much the user originally invested.
        cost = holding["shares"] * holding["purchase_price"]

        # Calculate the holding's current recorded value.
        current = holding["shares"] * holding["current_price"]

        # Add the amounts to the portfolio totals.
        total_invested += cost
        total_value += current

        # Calculate the gain or loss percentage for this holding.
        # We need to avoid dividing by zero.
        if cost > 0:
            percent = ((current - cost) / cost) * 100
        else:
            percent = 0

        # Store the results so we can use them in the UI and charts.
        holding_info.append({
            "ticker": holding["ticker"],
            "shares": holding["shares"],
            "cost_basis": cost,
            "market_value": current,
            "gain_loss": current - cost,
            "gain_loss_percent": percent
        })

    # Calculate what percentage of the portfolio each stock represents.
    for holding in holding_info:
        if total_value > 0:
            holding["allocation_percent"] = (
                holding["market_value"] / total_value
            ) * 100
        else:
            holding["allocation_percent"] = 0

    # Calculate the overall profit or loss for the portfolio.
    gain_loss = total_value - total_invested

    if total_invested > 0:
        gain_percent = (gain_loss / total_invested) * 100
    else:
        gain_percent = 0

    # Return the totals and individual holding information.
    return {
        "total_invested": total_invested,
        "total_value": total_value,
        "total_gain_loss": gain_loss,
        "total_gain_loss_percent": gain_percent,
        "holdings": holding_info
    }

