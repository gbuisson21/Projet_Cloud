import json

import os
import uuid
from pymongo import MongoClient


MAX_VALUE = float(os.environ.get("MAX_VALUE", 50))
MIN_VALUE = float(os.environ.get("MIN_VALUE", -50))

URL_DB = os.environ.get("URL_DB", "host.docker.internal")
PORT_DB = os.environ.get("PORT_DB", "27017")

client = MongoClient("mongodb://"+URL_DB+":"+ PORT_DB)




def add_in_db(event):
    collection = client["emiot"]["measurements"]

    collection.create_index("event_id", unique=True)
    collection.insert_one(event)
    print(f" element {event["type"]} ajouter dans measurements !")





def check_data(data) -> bool:
    if data['value'] < MIN_VALUE or data['value'] > MAX_VALUE:
        return True
    return False



def process_data(ch, method, properties, body):
    event = json.loads(body.decode())
    event["anomaly"] = check_data(event)
    event["event_id"] = str(uuid.uuid4())
    
    add_in_db(event=event)
    ch.basic_ack(delivery_tag=method.delivery_tag)
   

