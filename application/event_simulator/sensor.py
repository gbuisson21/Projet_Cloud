#liste de capteurs
import random
from datetime import datetime, timezone


#generation aléatoire
def get_random_values(sensor):
    data = [] 
    
    for item in sensor:
        if item["type"] == "temperature":
            value = random.gauss(20, 1)
        elif item["type"] == "humidity":
            value = random.gauss(50, 20)
        else:
            value = random.gauss(300,200)
    
        timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

        data.append(
            {
                "sensor_id": item["id"],
                "type": item["type"],
                "value": value,
                "unit": item["unit"],
                "timestamp": timestamp
                }
            )

    return data
