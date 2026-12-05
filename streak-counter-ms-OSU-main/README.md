# streak-counter-ms-OSU
## Streak Microservice

### Purpose:
This microservice was created to calculate the current & longest streak in consecutive days containing recorded user activity

## Requested Data:

### Install ZeroMQ:

```bash
pip install pyzmq
```

### Start the Microservice:

```bash
python streak_ms.py
```

### Create a REQ socket and connect to the microservice:

Socket Number: 1318

```python
import zmq

context = zmq.Context()
socket = context.socket(zmq.REQ)
socket.connect("tcp://localhost:1318")
```

### Create & Send Request:

```python
request = {
    "data": [
        "2026-12-04",
        "2026-12-03",
        "2026-12-01",
        "2026-11-30",
        "2026-11-29"
    ]
}

socket.send_json(request)
```

### Data Requirements:
- Dates must be provided in YYYY-MM-DD format.
- Dates do not need to be in chronological order.
- Duplicate dates are counted only once.
- Dates should not be in the future.
- Empty lists return zero for both streaks.

## Receive Data:

### Receive the response from MS:

```python
response = socket.recv_json()
```

### Example Response:

Assuming the current date is December 4, 2026:

```python
{
    "current_streak": 2,
    "longest_streak": 3
}
```

### Response Fields:

- current_streak: The number of consecutive activity days
  ending today or yesterday. Returns zero if the streak
  has ended.
- longest_streak: The highest number of consecutive activity
  days within the provided dataset.

## Testing:

Start the microservice in one terminal and run the client
in a separate terminal.

```bash
python client.py
```