#envoie des data par post
import requests

url = '127.0.0.1'
route = "/api/events"

def send_data(data):
    requests.post(url+route, json = data)

  

