#boucle principale
import sensor
import sender

sensors_list = [
        {"id" : "sensor-001" , "type": "temperature", "unit": "celsius"}, 
        {"id" : "sensor-002" , "type": "humidity", "unit": "%"}, 
        {"id" : "sensor-003" , "type": "air_quality", "unit": "ppm"}
    ]


data = sensor.get_random_values(sensor=sensors_list)

sender.send_data(data)