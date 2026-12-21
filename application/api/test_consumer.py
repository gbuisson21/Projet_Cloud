import json
import os

import pika

params = pika.ConnectionParameters(host=os.environ.get("RABBITMQ_HOST", "localhost"))
connection = pika.BlockingConnection(params)
channel = connection.channel()

channel.exchange_declare(exchange="emiot", exchange_type="topic", durable=True)
channel.queue_declare(queue="sensor_raw", durable=True)
channel.queue_bind(queue="sensor_raw", exchange="emiot", routing_key="sensor.raw")


def on_message(ch, method, properties, body):
    event = json.loads(body)
    print(f"[{method.routing_key}] {event}")
    ch.basic_ack(delivery_tag=method.delivery_tag)  # confirme : RabbitMQ retire le message de la file


channel.basic_consume(queue="sensor_raw", on_message_callback=on_message)
print("En attente de messages sur 'sensor_raw'... (CTRL+C pour quitter)")
channel.start_consuming()