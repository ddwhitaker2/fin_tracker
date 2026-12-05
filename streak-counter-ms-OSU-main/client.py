import zmq

context = zmq.Context()
socket = context.socket(zmq.REQ)
socket.connect("tcp://localhost:1318")


def streak_handler(data):
    request = {
        "data": data
    }

    socket.send_json(request)
    response = socket.recv_json()

    return response


dates = [
    "2026-12-04",
    "2026-12-03",
    "2026-12-01",
    "2026-11-30",
    "2026-11-29"
]

response = streak_handler(dates)

print(response)