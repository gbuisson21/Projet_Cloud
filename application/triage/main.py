import json
import os

import pika

# Connexion RabbitMQ (variables d'environnement, valeurs par défaut pour le local)
RABBITMQ_HOST = os.environ.get("RABBITMQ_HOST", "localhost")
RABBITMQ_PORT = int(os.environ.get("RABBITMQ_PORT", 5672))
RABBITMQ_USER = os.environ.get("RABBITMQ_USER", "guest")
RABBITMQ_PASSWORD = os.environ.get("RABBITMQ_PASSWORD", "guest")

EXCHANGE = "emiot"
VALID_TYPES = {"temperature", "humidity", "air_quality"}


def on_message(channel, method, properties,  body):
    # Lecture du JSON : message illisible -> rejeté
    try:
        event = json.loads(body)
        event_type = event["type"]
        sensor_id = event["sensor_id"]
    except (json.JSONDecodeError, KeyError, TypeError):
        print(f"Message illisible, rejeté : {body!r}")
        # requeue=False : on le supprime, sinon il reviendrait en boucle
        channel.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
        return

    # Type non géré -> rejeté
    if event_type not in VALID_TYPES:
        print(f"Type inconnu '{event_type}', rejeté")
        channel.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
        return

    # Nouvelle clé, ex : "temperature.sensor-001" -> reçue par le service qui écoute "temperature.*"

    routing_key = f"{event_type}.{sensor_id}"
    channel.basic_publish(
        exchange=EXCHANGE,
        routing_key=routing_key,
        body=json.dumps(event),
        properties=pika.BasicProperties(
            content_type="application/json",
            delivery_mode=pika.DeliveryMode.Persistent,
        ),
    )
    # Confirme le traitement APRÈS republication : RabbitMQ retire le message de sensor_raw
    channel.basic_ack(delivery_tag=method.delivery_tag)
    print(f"[sensor.raw] -> [{routing_key}] {event}")


def main():
    params = pika.ConnectionParameters(
        host=RABBITMQ_HOST,
        port=RABBITMQ_PORT,
        credentials=pika.PlainCredentials(RABBITMQ_USER, RABBITMQ_PASSWORD),
        heartbeat=60,  # garde la connexion vivante entre deux messages
    )

    connection = pika.BlockingConnection(params)
    channel = connection.channel()

    channel.exchange_declare(exchange=EXCHANGE, exchange_type="topic", durable=True)

    channel.queue_declare(queue="sensor_raw", durable=True)
    channel.queue_declare(queue="temperature", durable=True)
    channel.queue_declare(queue="humidity", durable=True)
    channel.queue_declare(queue="air_quality", durable=True)


    channel.queue_bind(queue="sensor_raw", exchange=EXCHANGE, routing_key="sensor.raw")
    channel.queue_bind(queue="temperature", exchange=EXCHANGE, routing_key="temperature.*")
    channel.queue_bind(queue="humidity", exchange=EXCHANGE, routing_key="humidity.*")
    channel.queue_bind(queue="air_quality", exchange=EXCHANGE, routing_key="air_quality.*")




    channel.basic_qos(prefetch_count=10)  # max 10 messages en cours de traitement à la fois
    channel.basic_consume(queue="sensor_raw", on_message_callback=on_message)

    print(f"Triage en attente sur '{"sensor_raw"}'...")
    channel.start_consuming()  # boucle infinie : attend et traite les messages


if __name__ == "__main__":
    main()
