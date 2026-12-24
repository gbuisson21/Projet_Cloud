import json

import os
import uuid

MAX_VALUE =  os.environ.get("MAX_VALUE", 50)
MIN_VALUE =  os.environ.get("MIN_VALUE", -50)


def check_data(data) -> bool:
    if data['value'] < MIN_VALUE or data['value'] > MAX_VALUE:
        return False
    return True



def process_data(ch, method, properties, body) -> bool:
    event = json.loads(body.decode())
    event["anomaly"] = check_data(event)
    event["event_id"] = str(uuid.uuid4())
    
    #fct ecrire dans la db

    ch.basic_ack(delivery_tag=method.delivery_tag)
   

