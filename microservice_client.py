
# This file is going to handle communication with all the microservices
# We are going to use ZeroMQ like we did for the other assignments

import zmq
import logging
from pathlib import Path


# Ports for each of the microservices
SEARCH_PORT = 1314
RANDOM_PORT = 1315
STREAK_PORT = 1318
GRAPH_PORT = 5555


# setup a log file so we can see what the microservices are doing
log_file = Path(__file__).resolve().with_name("microservice_log.txt")

logging.basicConfig(
    filename=log_file,
    level=logging.INFO,
    format="%(asctime)s | %(message)s",
    filemode="a"
)

# We also want to print the same information in PyCharm
logger = logging.getLogger("microservices")

console = logging.StreamHandler()
console.setFormatter(logging.Formatter("%(asctime)s | %(message)s"))
logger.addHandler(console)

logger.setLevel(logging.INFO)


# first we need a function that can communicate with each microservice
def send_request(port, data):

    # create our context and socket
    context = zmq.Context()
    socket = context.socket(zmq.REQ)

    # set a timeout so the program doesnt wait forever
    socket.setsockopt(zmq.RCVTIMEO, 3000)
    socket.setsockopt(zmq.SNDTIMEO, 3000)
    socket.setsockopt(zmq.LINGER, 0)

    # figure out which microservice we are talking to
    services = {
        1314: "SEARCH FILTER",
        1315: "RANDOMIZER",
        1318: "STREAK COUNTER",
        5555: "DATA VISUALIZATION"
    }

    name = services.get(port, "UNKNOWN SERVICE")

    try:
        # connect to the microservice
        socket.connect(f"tcp://localhost:{port}")

        # log the request before sending it
        logger.info(f"{name} | PORT {port} | REQUEST SENT: {data}")

        socket.send_json(data)

        # retrieve the response
        response = socket.recv_json()

        # we dont want to print the entire base64 image into our log file
        # so we will replace it with a short message
        log_response = response.copy()

        if "image" in log_response:
            log_response["image"] = "[PNG IMAGE DATA]"

        logger.info(f"{name} | PORT {port} | RESPONSE RECEIVED: {log_response}")

        return response

    except zmq.Again:
        message = f"{name} did not respond on port {port}"
        logger.error(message)

        return {
            "status": "error",
            "message": message
        }

    except zmq.ZMQError as error:
        logger.error(f"{name} | ERROR: {error}")

        return {
            "status": "error",
            "message": str(error)
        }

    finally:
        # close the socket and context
        socket.close()
        context.term()


# -=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-
# Search Filter MS
# -=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-

def filter_holdings(holdings, ticker):

    data = {}

    # convert our sqlite rows into a dictionary
    for holding in holdings:
        data[str(holding["id"])] = {
            "id": holding["id"],
            "portfolio_id": holding["portfolio_id"],
            "ticker": holding["ticker"],
            "shares": holding["shares"],
            "purchase_price": holding["purchase_price"],
            "current_price": holding["current_price"]
        }

    request = {
        "data": data,
        "filters": {
            "ticker": ticker.strip().upper()
        }
    }

    return send_request(SEARCH_PORT, request)


# -=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-
# Randomizer MS
# -=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-

def select_random_holding(holdings):

    if not holdings:
        return {
            "status": "error",
            "message": "No holdings available."
        }

    ids = []

    for holding in holdings:
        ids.append(holding["id"])

    request = {
        "data": ids
    }

    return send_request(RANDOM_PORT, request)


# -=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-
# Streak Counter MS
# -=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-

def get_streaks(dates):

    request = {
        "data": dates
    }

    return send_request(STREAK_PORT, request)


# -=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-
# Data Visualization MS
# -=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-

def generate_chart(labels, series, graph_type="bar",
                   title="Portfolio Chart", xlabel="Stock", ylabel="Value"):

    request = {
        "graph_type": graph_type,
        "title": title,
        "xlabel": xlabel,
        "ylabel": ylabel,
        "labels": labels,
        "series": series
    }

    return send_request(GRAPH_PORT, request)


# Test code

if __name__ == "__main__":

    request = {
        "data": ["AAPL", "MSFT", "NVDA"]
    }

    result = send_request(RANDOM_PORT, request)

    print(result)
