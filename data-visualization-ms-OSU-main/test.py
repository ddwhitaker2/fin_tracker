"""
Test file

For client side testing, I recommend create a graph request and then sending and saving.

The request will look like this:
request = create_request(series = {"finances": [100,200,250,300,400,500]}, labels = ["Jan", "Feb", "Mar", "Apr", "May", "Jun"]), graph_type = "bar", title = "Monthly finances")
"""

# This was the basic test that I created - Danny
from client import create_request, send_request, save_graph

request = create_request(
    series={"Sales": [10, 20, 15, 30, 25]},
    labels=["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
    graph_type="line",
    title="Weekly Sales",
    xlabel="Day",
    ylabel="Sales"
)

response = send_request(request)

print(response["result"])
print(response["message"])

if response["result"] == "success":
    save_graph(response, "test_graph.png")