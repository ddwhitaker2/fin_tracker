"""
Data Visualization - Server Side

This program will receive the numerical data from a client through ZeroMQ. It will then utilize matplotlib to create
visualizations and return the generated graph to the client.

Author: Danny Whitaker
"""

# imports
import matplotlib
import zmq
import io
import base64
import math


"""
Configs - Server Side
"""
# ZeroMQ port
PORT = 5555

# Matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

# Graph Support
SUPPORTED_GRAPHS = ("bar", "line")

# Graph configs
DEFAULT_GRAPH = "line"
DEFAULT_TITLE = "Data Visualization"
DEFAULT_X_LABEL = "Category"
DEFAULT_Y_LABEL = "Value"

# Image configs
FIGURE_SIZE = (8,5) # some people prefer 16x9 or etc...
IMAGE_FORMAT = "png" # if I work on this in the future, I would like to add jpeq support
DPI = 120

# Main Code:
def validate_request(request):
    """
    This function will take in the generate graph request from the client and validate the information. This process
    will check the following:
    - Graph type
    - numerical data
    - series lengths
    - data labels

    :param request:
    :return:
    """

    # Is the request a dict?
    if not isinstance(request, dict):
        raise ValueError("Invalid request. Request must be a dictionary.")

    # Retrieve graph request type
    graph_type = request.get("graph_type", DEFAULT_GRAPH)
    if graph_type not in SUPPORTED_GRAPHS:
        raise ValueError("Unsupported graph type.")

    # Retrieve numerical series
    series = request.get("series")

    # Verify the dataset is real. Make sure its not empty
    if not isinstance(series, dict) or not series:
        raise ValueError("Invalid request. Dataset is empty or invalid.")

    # validate numerical series
    data_length = None
    for name, values in series.items():
        if not isinstance(values, list) or not values:
            raise ValueError(f"Invalid request. Series '{name}' is empty or invalid.")

        # We need to check that each value is numerical and finite
        for value in values:
            if type(value) not in (int, float):
                raise ValueError("Data values must be numeric.")

            if not math.isfinite(value):
                raise ValueError("Data values must be finite.")

        # Establish expected length
        if data_length is None:
            data_length = len(values)

        # Verify that everything is of equal lengths
        elif len(values) != data_length:
            raise ValueError("Error. All series must have equal lengths.")

    # Check for data labels
    labels = request.get("labels")

    # Check labels too
    if labels is not None:
        if not isinstance(labels, list):
            raise ValueError("Data labels must be a list.")

        if len(labels) != data_length:
            raise ValueError("Labels must must the number of data points")

    return data_length

# Graph Generation function
# While making this, its important to keep in mind that the client sends a dictionary.
def generate_graph(request):
    """
    This function will generate a graph using the information provided by the client request.

    :param request:
    :return:
    """

    # Check data length
    data_length = validate_request(request)

    # retrieve graph config
    graph_type = request.get("graph_type", DEFAULT_GRAPH)
    graph_title = request.get("title", DEFAULT_TITLE)
    graph_xlabel = request.get("xlabel", DEFAULT_X_LABEL)
    graph_ylabel = request.get("ylabel", DEFAULT_Y_LABEL)
    graph_series = request["series"]
    labels = request.get("labels")

    # Generate default labels
    if labels is None:
        labels = list(range(1, data_length+1))

    # Establish horizontal pos
    positions = list(range(data_length))

    # Create graph using plt
    figure, ax = plt.subplots(figsize=FIGURE_SIZE)

    # Line Graph:
    if graph_type == "line":
        for name, values in graph_series.items():
            # Feel free to adjust the marker type
            ax.plot(positions, values, label=name, marker="o")

    # Bar Graph:
    elif graph_type == "bar":
        # determine the width of each bar based on the total number of items
        bar_width = 0.8 / len(graph_series)

        for index, (name, values) in enumerate(graph_series.items()):
            # calc the hori offset
            offset = (index - (len(graph_series) - 1) / 2) * bar_width

            bar_positions = [position + offset for position in positions]

            ax.bar(bar_positions, values, label=name, width=bar_width)

    # apply graph title and axis labels
    ax.set_title(graph_title)
    ax.set_xlabel(graph_xlabel)
    ax.set_ylabel(graph_ylabel)
    ax.set_xticks(positions)

    # feel free to modify this too
    ax.set_xticklabels(labels, rotation = 45, ha = "right")


    # Legend
    if len(graph_series) > 1:
        ax.legend()

    # Graph readability/usability stuffs
    # add a grid
    ax.grid(axis = "y", alpha = 0.25)
    ax.set_axisbelow(True)

    # adjust to prevent large labels
    # we can use tightlayout
    figure.tight_layout()
    return figure

# Lastly, we need to encode the graph so we can return it
def encode_graph(figure):
    """
    Converts the graph figure into Base64-encoded image so that we can send through ZeroMQ

    :param figure:
    :return:
    """

    try:
        # We need to create a memory buffer
        # like c lol
        with io.BytesIO() as buffer:
            # save graph to memory buffer
            figure.savefig(buffer, format=IMAGE_FORMAT, dpi=DPI)

            # encode the image as a string for transmission
            image = base64.b64encode(buffer.getvalue()).decode("utf-8")

        return image

    finally:
        # close the figure to release memory
        plt.close(figure)

# We need to actually process the request now.
# So the next function will generate the graph and then encode and send back
# I will implement error handling here too
def process_request(request):
    """
    This function will generate a graph given the request and then encode and send the graph back.

    :param request:
    :return:
    """

    try:
        # gen graph
        figure = generate_graph(request)

        # encode graph
        image = encode_graph(figure)

        # Create a response for the client
        response = {
            "result": "success",
            "message": "The request graph was successfully generated!",
            "format": IMAGE_FORMAT,
            "image": image
        }

    except ValueError as error:
        # Error response:
        response = {
            "result": "error",
            "message": f"There has been an unexpected error: {str(error)}"
        }

    except Exception as error:
        # response
        response = {
            "result": "error",
            "message": "Unable to generate graph!"
        }

        print(f"Graph generation error encountered: {error}")

    finally:
        # Release all remaining figures
        plt.close("all")

    return response

# Create main to init the ZeroMQ pipeline
def main():
    """
    Init the ZeroMQ server and listen for graph requests

    :return:
    """

    # Init ZeroMQ
    context = zmq.Context()
    socket = context.socket(zmq.REP)
    socket.bind(f"tcp://*:{PORT}")

    # Print message
    print(f"Server has started successfully. Data Visualization Microservice running on port {PORT}...")

    try:
        # listen for requests
        while True:

            # Receive a json request
            try:
                request = socket.recv_json()

            except ValueError:
                socket.send_json({
                    "result": "error",
                    "message": "Invalid JSON request"
                })
                continue

            print("Received the graph generation request.")

            # Process the request
            response = process_request(request)

            # Send response back
            socket.send_json(response)

            # return message
            print(f"Response set: {response['result']}")

    except KeyboardInterrupt:
        print("\nShutting down microservice...")

    finally:
        # close the socket and terminate the context
        socket.close()
        context.term()


if __name__ == "__main__":
    main()
