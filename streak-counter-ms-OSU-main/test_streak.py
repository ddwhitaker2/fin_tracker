import zmq

context = zmq.Context()
socket = context.socket(zmq.REQ)
socket.connect("tcp://localhost:1318")

request = {
    "data": [
        "2026-12-04",
        "2026-12-01",
        "2026-11-29",
        "2026-11-30",
        "2026-12-03"
    ]
}

socket.send_json(request)
response = socket.recv_json()

print(response)