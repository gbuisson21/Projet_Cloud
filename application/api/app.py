from datetime import datetime

from flask import Flask, jsonify, request

app = Flask(__name__)

EVENTS = []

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


@app.get("/api/health")
def health():
    return jsonify({"status": "ok"}), 200


@app.post("/api/events")
def receive_event():
    event = request.get_json(silent=True)

    error = validate_event(event)
    if error:
        return jsonify({"error": error}), 400

    EVENTS.append(event)
    return jsonify({"status": "accepted"}), 202


@app.get("/api/measurements")
def list_measurements():
    event_type = request.args.get("type")
    limit = request.args.get("limit", default=50, type=int)

    if event_type and event_type not in VALID_TYPES:
        return jsonify({"error": f"'type' doit être parmi : {', '.join(sorted(VALID_TYPES))}"}), 400

    if limit is None or limit < 1:
        return jsonify({"error": "'limit' doit être un entier positif"}), 400

    results = [e for e in EVENTS if event_type is None or e["type"] == event_type]
    results.sort(key=lambda e: e["timestamp"], reverse=True)

    return jsonify(results[:limit]), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001, debug=False)
