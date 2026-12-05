import zmq

use_these_dict = {
    "Burrito": {
        "price": 2.99,
        "meal": "breakfast"
    },
    "Chilaquiles": {
        "price": 4.99,
        "meal": "breakfast"
    },
    "Carne Asada Tacos": {
        "price": 6.99,
        "meal": "lunch"
    },
    "Chimichanga": {
        "price": 6.99,
        "meal": "lunch"
    },
    "Posole": {
        "price": 5.99,
        "meal": "dinner"
    },
    "Quesadilla": {
        "price": 4.99,
        "meal": "dinner"
    },
    "Flan": {
        "price": 3.99,
        "meal": "dessert",
    },
    "Tres Leches Cake": {
        "price": 3.99,
        "meal": "dessert"
    }
}

use_these_list = ["The Matrix", "Inception", "Interstellar", "The Dark Knight", "The Lord of the Rings"]

context = zmq.Context()
socket = context.socket(zmq.REQ)
socket.connect("tcp://localhost:1315")

def random_handler(data):
    print(f"Sending request to randomizer microservice...")

    request = {
        "data": data
    }

    socket.send_json(request)
    response = socket.recv_json()
    return response

# Dictionary dataset example
dict_response = random_handler(list(use_these_dict.keys()))
print(dict_response["result"])

# List dataset example
list_response = random_handler(use_these_list)
print(list_response["result"])