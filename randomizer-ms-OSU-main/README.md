# randomizer-ms-OSU
## Randomizer Microservice

Developers: Jaime Sumner, Danny Whitaker, and Alyson Cox

### Purpose:

This microservice provides several randomizer operations, including selecting random item from a list, generating random int, generating random percentages,
and selecting a sample of items from a list.

## Requesting Data:

### Install ZeroMQ:

```pip install pyzmq```

### Start Microservice:

'''bash
python randomizer_ms.py
'''

### Create a REQ socket and connect to the microservice:

Socket Number: 1315

```
import zmq

context = zmq.Context()
socket = context.socket(zmq.REQ)
socket.connect(f"tcp://localhost:1315")
```

### Create and send a request:

```
request = {
    "data": ["Burrito", "Chilaquiles", "Carne Asada Tacos", "Chimichanga", "Posole", "Quesadilla", "Flan", "Tres Leches Cake"]
}

socket.send_json(request)
```

### Example Data Format:

```
list_of_items = ["Burrito", "Chilaquiles", "Carne Asada Tacos", "Chimichanga", "Posole", "Quesadilla", "Flan", "Tres Leches Cake"]
```

### Example Request Format:

When using the original randomizer operation, the data field must contain a nonempty list of items. Additional operations can be used
by specifing the use of the operation field.

```
{
    "data": [...]
}
```

### Random Number Generator:

Generates a rand int between 1 and 1000

```
request = {
    "operation": "random_number"
}

socket.send_json(request)
```

### Random Range:

Generates a random integer between a specified range (min, max). The min cannot exceed the max. Both bounds are inclusive

```
request = {
    "operation": "random_range",
    "min": 100,
    "max": 5000
}

socket.send_json(request)
```

### Random Percentage:

Generates a random percentage rounded to two decimal places.
Negative percentages are supported

```
request = {
    "operation": "random_percentage",
    "min": -10,
    "max": 15
}

socket.send_json(request)
```

### Random Sample:
Selects a specified number of items from a list without replacement. The count must be between 1 and the length of the list

```
request = {
    "operation": "random_sample",
    "data": ["Apple", "Banana", "Orange"],
    "count": 2
}

socket.send_json(request)
```

## Receiving Data:

### Receive the response:

```
response = socket.recv_json()
```

### Response Format:

Successful Response:

```
{
    "status": "success",
    "result": "Chimichanga",
    "message": "Randomizer complete"
}
```

Error (TypeError):

```
{
    "status": "error",
    "result": None,
    "message": "TypeError: Data must be a list."
}
```

Error (ValueError):

```
{
    "status": "error",
    "result": None,
    "message": "ValueError: Data must not be empty."
}
```

### Error Handling

The microservice has been implemented to handle the following exceptions:
- TypeError: Invalid data types
- ValueError: Empty list, invalid bounds, or invalid sample counts
- KeyError: Missing required request fields

The microservice returns an error response and continues processing incoming requests.

### Unit Testing:

The microservice includes 11 unit tests that verify if the randomization functions work.

To run the unit tests:

```bash
python -m unittest randomizer_test -v
```

The microservice does not need to be running to execute the tests.

## Backward Compatibility:

The original randomzier reqeust and response formats remain unchanged. Implementations that used the old implementation do not need to specify an operation or modify their implementation.