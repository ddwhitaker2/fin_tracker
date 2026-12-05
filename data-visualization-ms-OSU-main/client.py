"""
Data Visualization Microservice : Client Side

This program will provide the necessary functions for constructing graph requests, establish communication through
ZeroMQ, and returning the graphs to the user

Author: Danny Whitaker
"""

# Imports
import zmq
import base64

"""
I created this section to be a config file of sorts for this program since this program
is a bit more complicated than previous programs.
"""
# Connection information
HOST = 'localhost'
PORT = 5555

# Graph Information
DEFAULT_GRAPH_TYPE = "line"
DEFAULT_GRAPH_TITLE = "Data Visualization"
DEFAULT_X_LABEL = "Category"
DEFAULT_Y_LABEL = "Value"
DEFAULT_FILENAME = "graph.png"

# Main code work:
def create_request(series, labels = None, graph_type = DEFAULT_GRAPH_TYPE, title = DEFAULT_GRAPH_TITLE, xlabel = DEFAULT_X_LABEL, ylabel = DEFAULT_Y_LABEL):
    """
    This function constructs a request dictionary for the data visualization microservice

    :param series:
    :param labels:
    :param graph_type:
    :param title:
    :param xlabel:
    :param ylabel:
    :return dict:
    """

    request = {
        "graph_type": graph_type,
        "title": title,
        "xlabel": xlabel,
        "ylabel": ylabel,
        "labels": labels,
        "series": series,
    }

    return request

def send_request(request):
    """
    This function sends a request through ZeroMQ.

    :param request:
    :return:
    """

    # Establish ZeroMQ context
    context = zmq.Context()

    # Create Socket
    socket = context.socket(zmq.REQ)

    # Connect to server
    socket.connect(f"tcp://{HOST}:{PORT}")

    # I decided to use a try statement here instead of direct so that we can have error handling
    try:
        # send request as json
        socket.send_json(request)

        # Receive response
        response = socket.recv_json()
        return response

    finally:
        # Close socket and terminate context
        socket.close()
        context.term()

# Lastly we need a function to save all graphs that we created. I decided to import Base64 so that we have base64
# encoded images. The following function will allow us to decode the images
def save_graph(response, filename=DEFAULT_FILENAME):
    """
    This function saves the graph as a png
    :param response:
    :param filename:
    :return:
    """

    # Check if the graph was successfully generated
    if response["result"] != "success":
        raise ValueError(response["message"])

    # Decode the base64 image
    image = base64.b64decode(response["image"])

    # save image
    with open(filename, "wb") as file:
        # We can just simply write the image here
        file.write(image)

    return filename