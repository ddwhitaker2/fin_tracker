import zmq

PORT = 1314

context = zmq.Context()
socket = context.socket(zmq.REP)
socket.bind(f"tcp://*:{PORT}")

print(f"Search Filter Microservice running on port {PORT}...")

while True:
    request = socket.recv_json()
    print(f"Received filter request...")

    filtered_results = {}
    count = 0

    try:
        data = request["data"]
        filters = request["filters"]

        for key, item in data.items():

            match = True

            # Compare each filter field with the current record
            for field, value in filters.items():
                if item.get(field) != value:
                    match = False
                    break

            # Store matching records and track total matches
            if match:
                filtered_results[key] = item
                count += 1

        if filtered_results:
            response = {
                "status": "success",
                "result": filtered_results,
                "message": f"{count} item(s) found",
                "count": count,
            }
        else:
            response = {
                "status": "success",
                "result": {},
                "message": "No items found",
                "count": count
            }

    except KeyError:
        response = {
            "status": "error",
            "result": None,
            "message": "Invalid request format",
            "count": None
        }

    except AttributeError:
        response = {
            "status": "error",
            "result": None,
            "message": "Invalid data type",
            "count": None
        }

    print(f"Sending response: {response}")
    socket.send_json(response)
    