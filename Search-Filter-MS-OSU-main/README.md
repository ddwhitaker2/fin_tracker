# Search-Filter-MS-OSU
## Search Filter Microservice

Developers: Jennifer River, Jaime Sumner, and Danny Whitaker

### Purpose:

This microservice filters a dataset using filter criteria and returns all matching records. A record
must match all specified criteria to be included in the results.

## Requesting Data:

### Install ZeroMQ:

```pip install pyzmq```

### Create a REQ socket and connect to the microservice:

Socket Endpoint: 1314

```
import zmq

PORT = 1314

# Set up environment so sockets can be created.
context = zmq.Context()

# Create REQ socket
socket = context.socket(zmq.REQ)

# Connect to remote socket
print(f"Connecting to microservice...")
socket.connect(f"tcp://localhost:{PORT}")
```

### Create and send a request:

```
# Send the filter request
print(f"Sending request...")

request = {
    "data": records,
    "filters": {
        "category": "focus",
        "difficulty": "easy"
    }
}

socket.send_json(request)
```

### Example Data Format:
```
records = {
	"record1": {
        "category": "focus",
        "difficulty": "easy"
    }
}
```

### Example Request Format:
The data parameter should contain a dictionary of records.

Each filter field must correspond to a field present within the dataset records.
```
{
    "data": records,
    "filters": {
        "category": "focus",
        "difficulty": "easy"
    }
}
```

## Receiving Data:

### Receive the response:
```
# Receive the response
response = socket.recv_json()
```

### Print the result:
```
# Print the result
if response["status"] == "error":
    print(f"Error received: {response['message']}")

else:
    print(f"Matches received:")
    for record in response['result']:
        print(f"{record}")

    print(f"Message: {response['message']}")
    print(f"Count: {response['count']}")
```

### Response Format:
If matching records are found:
```
{
    "status": "success",
    "result": {...},
    "message": "2 item(s) found",
    "count": 2
}
```

If no matching records are found:
```
{
    "status": "success",
    "result": {},
    "message": "No items found",
    "count": 0
}
```

Error (Invalid request):
```
{
    "status": "error",
    "result": None,
    "message": "Invalid request format",
    "count": None
}
```

Error (Invalid data type):
```
{
    "status": "error",
    "result": None,
    "message": "Invalid data type",
    "count": None
}
```

### Complete Example
```
import zmq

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
    }
}

request = {
    "data": records,
    "filters": {
        "category": "focus",
        "difficulty": "easy"
    }
}

socket.send_json(request)

# Receive the response
response = socket.recv_json()

# Print the result
if response["status"] == "error":
    print(f"Error received: {response['message']}")

else:
    print(f"Matches received:")
    for record in response["result"]:
        print(f"{record}")

    print(f"Message: {response['message']}")
    print(f"Count: {response['count']}")
```

## UML Sequence Diagram

![UML Sequence Diagram](sequence_diagram.png)