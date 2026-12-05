import time
import zmq

PORT = 1314

# Set up environment so sockets can be created
context = zmq.Context()

# Create REQ socket
socket = context.socket(zmq.REQ)

# Connect to remote socket
print(f"Connecting to microservice...")
socket.connect(f"tcp://localhost:{PORT}")

# Send the filter request
print(f"Sending request...")

records = {
    "record1": {
        "category": "focus",
        "difficulty": "easy"
    },
    "record2": {
        "category": "fun",
        "difficulty": "easy"
    },
    "record3": {
        "category": "focus",
        "difficulty": "easy"
    },
    "record4": {
        "category": "focus",
        "difficulty": "easy"
    }
}

request = {
    "data": records,
    "filters": {
        "category": "focus",
        "difficulty": "easy"
    }
}

time.sleep(1)
socket.send_json(request)

# Receive the response
response = socket.recv_json()
time.sleep(1)

# Print the result
if response["status"] == "error":
    print(f"Error received: {response['message']}")

else:
    print(f"Matches received:")
    for record in response['result']:
        print(f"{record}")

    print(f"Message: {response['message']}")
    print(f"Count: {response['count']}")
    