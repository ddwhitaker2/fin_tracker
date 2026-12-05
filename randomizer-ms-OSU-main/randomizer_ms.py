"""
Randomizer Microservice

This microservice receives a list through ZeroMQ and hten returns a randomly selected item to the client

Authors: Jaime Sumner, Danny Whitaker, Alyson Cox
"""

import random
import zmq
import math

def randomizer(data):
    """
    Select a random item from a list
    
    Args:
    data(list): A list of items for the MS to choose from
    
    Returns:
    A randomly selected item from the list
    
    Raises: (errors)
    TypeError: If data is not a list
    ValueError: If the list is empty
    """

    if not isinstance(data, list):
        raise TypeError("Data must be a list.")

    if not data:
        raise ValueError("Data must not be empty.")

    return random.choice(data)

def random_number_generator():
    """
    Generates a random number (int) between 1 and 1000
    
    Return:
    rand int: a randomly generated int between 1 and 1000
    """
    return random.randint(1, 1000)

def random_range(min, max):
    """
    Generates a rand int with a specified range
    
    Args:
    min(int)
    max(int)
    
    Returns:
    int: rand gen int
    
    Raises:
    TypeError: If the bounds are int
    ValueError: If the min exceeds the max
    """
    
    if type(min) is not int or type(max) is not int:
        raise TypeError("Bounds must be ints")
    
    if min > max:
        raise ValueError("Min cannot exceed max")
    
    return random.randint(min, max)

def random_percentage(min, max):
    """
    Generates a random percentage number within a specified range
    
    Args:
    min (int or float)
    max (int or float)
    
    Returns:
    float: a random percentage
    
    Raises:
    TypeError
    ValueError
    """
    if type(min) not in (int, float) or type(max) not in (int, float):
        raise TypeError("Bounds must be numbers")
    
    if not math.isfinite(min) or not math.isfinite(max):
        raise ValueError("Bounds must be finite")

    if min > max:
        raise ValueError("Min cannoto exceed max")
    return round(random.uniform(min, max), 2)

def random_sample(data, count):
    """
    Selects a specified number of items from a list without replacement


    Args:
    data (list)
    count (int)
    
    Returns:
    list
    
    Raises:
    TypeError
    ValueError
    """
    if not isinstance(data, list):
        raise TypeError("Data must be a list.")
    
    if type(count) is not int:
        raise TypeError("Count must be an integer.")
    
    if not data:
        raise ValueError("Data must not be empty")
    
    if count < 1 or count > len(data):
        raise ValueError("Count must be between 1 and the list length.")
    
    return random.sample(data, count)
    
def main():
    """
    Start the randomizer microservice, process incoming
    requests, and return responses through ZeroMQ.
    """
    context = zmq.Context()
    socket = context.socket(zmq.REP)
    socket.bind("tcp://*:1315")
    print("Randomizer Microservice running on port 1315...")

    while True:
        try:
            request = socket.recv_json()
            print("Received randomizer request...")

            if not isinstance(request, dict):
                raise TypeError("Request must be a dictionary.")

            operation = request.get("operation")

            if operation == "random_number":
                random_result = random_number_generator()

            elif operation == "random_range":
                minimum = request["minimum"]
                maximum = request["maximum"]
                random_result = random_range(minimum, maximum)

            elif operation == "random_percentage":
                minimum = request["minimum"]
                maximum = request["maximum"]
                random_result = random_percentage(minimum, maximum)

            elif operation == "random_sample":
                data = request["data"]
                count = request["count"]
                random_result = random_sample(data, count)

            else:
                data = request["data"]
                random_result = randomizer(data)
                
            response = {
                "status": "success",
                "result": random_result,
                "message": "Randomizer complete"
            }

        except (TypeError, ValueError, KeyError) as e:
            response = {
                "status": "error",
                "result": None,
                "message": f"{type(e).__name__}: {e}"
            }

        print(f"Sending response: {response}")
        socket.send_json(response)


if __name__ == "__main__":
    main()
        

        
    