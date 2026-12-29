import pika
import os
from data import process_data

RABBITMQ_HOST = os.environ.get("RABBITMQ_HOST", "localhost")
RABBITMQ_PORT = int(os.environ.get("RABBITMQ_PORT", 5672))
RABBITMQ_USER = os.environ.get("RABBITMQ_USER", "guest")
RABBITMQ_PASSWORD = os.environ.get("RABBITMQ_PASSWORD", "guest")

TYPE =  os.environ.get("TYPE", "temperature")



params = pika.ConnectionParameters(
    host=RABBITMQ_HOST,
    port=RABBITMQ_PORT,
    credentials=pika.PlainCredentials(RABBITMQ_USER, RABBITMQ_PASSWORD),
)

connection = pika.BlockingConnection(params)


channel = connection.channel()


channel.basic_qos(prefetch_count=1)



channel.exchange_declare(exchange="emiot", exchange_type="topic", durable=True)
channel.queue_declare(queue=TYPE, durable=True)
channel.queue_bind(queue=TYPE, exchange="emiot", routing_key=f"{TYPE}.*")

channel.basic_consume(queue=TYPE , on_message_callback=process_data)
channel.start_consuming()