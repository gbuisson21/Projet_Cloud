import json
import os
from datetime import datetime

import pika
from flask import Flask, jsonify, request
from pymongo import DESCENDING, MongoClient
from pymongo.errors import PyMongoError

app = Flask(__name__)

# --- Configuration RabbitMQ (variables d'environnement, utiles pour Docker/Kubernetes) ---
RABBITMQ_HOST = os.environ.get("RABBITMQ_HOST", "localhost")
RABBITMQ_PORT = int(os.environ.get("RABBITMQ_PORT", 5672))
RABBITMQ_USER = os.environ.get("RABBITMQ_USER", "guest")
RABBITMQ_PASSWORD = os.environ.get("RABBITMQ_PASSWORD", "guest")

EXCHANGE = "emiot"
RAW_ROUTING_KEY = "sensor.raw"
RAW_QUEUE = "sensor_raw"

# --- Configuration MongoDB ---
MONGO_URI = os.environ.get("MONGO_URI", "mongodb://localhost:27017/")
MONGO_DB = os.environ.get("MONGO_DB", "emiot")

# Un seul client pour toute l'application : il gère son propre pool de connexions et il est thread-safe.
# La connexion réelle n'est ouverte qu'à la première requête (l'API démarre même si Mongo est absent).
# serverSelectionTimeoutMS : on abandonne au bout de 3 s si Mongo ne répond pas (au lieu de 30 s).
mongo = MongoClient(MONGO_URI, serverSelectionTimeoutMS=3000)
# Collection remplie par les services temperature / humidity / air_quality
measurements = mongo[MONGO_DB]["measurements"]

REQUIRED_FIELDS = {"sensor_id", "type", "value", "unit", "timestamp"}
VALID_TYPES = {"temperature", "humidity", "air_quality"}


def validate_event(event):
    """Renvoie un message d'erreur, ou None si l'événement est valide."""
    if not isinstance(event, dict):
        return "Le corps doit être un objet JSON"

    missing = REQUIRED_FIELDS - event.keys()
    if missing:
        return f"Champs manquants : {', '.join(sorted(missing))}"

    if event["type"] not in VALID_TYPES:
        return f"'type' doit être parmi : {', '.join(sorted(VALID_TYPES))}"

    if isinstance(event["value"], bool) or not isinstance(event["value"], (int, float)):
        return "'value' doit être un nombre"

    if not isinstance(event["sensor_id"], str) or not event["sensor_id"]:
        return "'sensor_id' doit être une chaîne non vide"

    try:
        datetime.fromisoformat(event["timestamp"].replace("Z", "+00:00"))
    except (AttributeError, ValueError):
        return "'timestamp' doit être au format ISO 8601 (ex: 2026-12-13T15:30:00Z)"

    return None


def publish_event(event):
    """Publie l'événement sur l'exchange topic avec la clé 'sensor.raw'."""
    params = pika.ConnectionParameters(
        host=RABBITMQ_HOST,
        port=RABBITMQ_PORT,
        credentials=pika.PlainCredentials(RABBITMQ_USER, RABBITMQ_PASSWORD),
    )
    # Une connexion par requête : BlockingConnection n'est pas thread-safe et Flask est multi-thread.
    connection = pika.BlockingConnection(params)
    try:
        channel = connection.channel()

        # Déclarations idempotentes : si ça existe déjà, RabbitMQ ne fait rien.
        channel.exchange_declare(exchange=EXCHANGE, exchange_type="topic", durable=True)
        channel.queue_declare(queue=RAW_QUEUE, durable=True)
        channel.queue_bind(queue=RAW_QUEUE, exchange=EXCHANGE, routing_key=RAW_ROUTING_KEY)

        channel.basic_publish(
            exchange=EXCHANGE,
            routing_key=RAW_ROUTING_KEY,
            body=json.dumps(event),
            properties=pika.BasicProperties(
                content_type="application/json",
                delivery_mode=pika.DeliveryMode.Persistent,
            ),
        )
    finally:
        connection.close()


def parse_query():
    """Lit ?type= et ?limit=. Renvoie (filtre_mongo, limit, réponse_erreur_ou_None)."""
    event_type = request.args.get("type")
    limit = request.args.get("limit", default=50, type=int)

    if event_type and event_type not in VALID_TYPES:
        error = f"'type' doit être parmi : {', '.join(sorted(VALID_TYPES))}"
        return None, None, (jsonify({"error": error}), 400)

    if limit is None or limit < 1:
        return None, None, (jsonify({"error": "'limit' doit être un entier positif"}), 400)

    query = {"type": event_type} if event_type else {}
    return query, limit, None


def find_sorted(query, limit):
    """Cherche les mesures dans MongoDB, de la plus récente à la plus ancienne."""
    cursor = (
        measurements.find(query, {"_id": 0})  # on exclut _id : un ObjectId n'est pas sérialisable en JSON
        .sort("timestamp", DESCENDING)
        .limit(limit)
    )
    return list(cursor)


@app.get("/api/health")
def health():
    try:
        mongo.admin.command("ping")
        return jsonify({"status": "ok", "mongodb": "up"}), 200
    except PyMongoError:
        return jsonify({"status": "degraded", "mongodb": "down"}), 503


@app.post("/api/events")
def receive_event():
    event = request.get_json(silent=True)

    error = validate_event(event)
    if error:
        return jsonify({"error": error}), 400

    try:
        publish_event(event)
    except pika.exceptions.AMQPError as e:
        return jsonify({"error": f"RabbitMQ indisponible : {e!r}"}), 503

    # L'API n'écrit pas en base : ce sont les services temperature / humidity / air_quality
    # qui enregistrent la mesure dans MongoDB après analyse.
    return jsonify({"status": "accepted"}), 202


@app.get("/api/measurements")
def list_measurements():
    """Historique des mesures. Paramètres optionnels : ?type=temperature&limit=20"""
    query, limit, error = parse_query()
    if error:
        return error

    try:
        return jsonify(find_sorted(query, limit)), 200
    except PyMongoError as e:
        return jsonify({"error": f"MongoDB indisponible : {e}"}), 503


@app.get("/api/alerts")
def list_alerts():
    """Mesures anormales uniquement. Mêmes paramètres que /api/measurements."""
    query, limit, error = parse_query()
    if error:
        return error

    query["anomaly"] = True
    try:
        return jsonify(find_sorted(query, limit)), 200
    except PyMongoError as e:
        return jsonify({"error": f"MongoDB indisponible : {e}"}), 503


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001, debug=False)
