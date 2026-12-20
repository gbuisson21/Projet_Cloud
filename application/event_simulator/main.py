#boucle principale
import sensor
import sender
import os

api_url = os.environ.get("API_URL", "http://localhost")


sensors_list = [
        {"id" : "sensor-001" , "type": "temperature", "unit": "celsius"}, 
        {"id" : "sensor-002" , "type": "humidity", "unit": "%"}, 
        {"id" : "sensor-003" , "type": "air_quality", "unit": "ppm"}
    ]


data = sensor.get_random_values(sensor=sensors_list)

sender.send_data(data, api_url, 5001)