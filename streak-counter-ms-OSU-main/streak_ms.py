"""
Streak Microservice

Calculates the current and longest streak of consecutive days containing recorded user activity.
"""

import zmq
from datetime import datetime, timedelta

def calculate_streak(dates):
    """
    Calculates the current and longest streak from a list of dates.
    
    Args:
    
    Returns:
    
    """
    
    dates = sorted(set(dates))
    dates = [datetime.strptime(date, "%Y-%m-%d").date() for date in dates]
    
    if not dates:
        return {"current_streak": 0,
                "longest_streak": 0        
        }
        
    current = 1
    longest = 1
        
    for i in range(1, len(dates)):
        if dates[i] - dates[i - 1] == timedelta(days = 1):
            current += 1
        else:
            current = 1
                
        if current > longest:
            longest = current
        
    if dates[-1] < datetime.today().date() - timedelta(days = 1):
        current = 0
        
        
    return {
        "current_streak": current,
        "longest_streak": longest
    }
        
def main():
    context = zmq.Context()
    socket = context.socket(zmq.REP)
    socket.bind("tcp://*:1318")
    
    print("Streak Microservice is running on port 1318...")
    
    while True:
        request = socket.recv_json()
        response = calculate_streak(request["data"])
        socket.send_json(response)
        
    
if __name__ == "__main__":
    main()
        
        
        
        