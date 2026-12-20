import requests


route = "/api/events"

def send_data(data, url, port):
    try:
        for item in data:
            response = requests.post(url + ":" + str(port) + route, json=item, timeout=5)
            print(response.status_code, response.text)
    except requests.RequestException as e:
        print("Échec de l'envoi :", e)