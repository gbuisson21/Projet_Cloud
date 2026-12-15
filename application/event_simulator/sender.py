import requests

url = "http://127.0.0.1:5000"
route = "/api/events"

def send_data(data):
    try:
        for item in data:
            response = requests.post(url + route, json=item, timeout=5)
            print(response.status_code, response.text)
    except requests.RequestException as e:
        print("Échec de l'envoi :", e)