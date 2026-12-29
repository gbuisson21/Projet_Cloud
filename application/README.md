# Application

Les microservices de EMIoT. Chaque dossier contient un `Dockerfile` :

| Dossier | Rôle | Image |
| --- | --- | --- |
| `api/` | Reçoit les mesures (`POST /api/events`) et sert l'historique (`GET /api/measurements`, `GET /api/alerts`) | `emiot-api` |
| `event_simulator/` | Génère une mesure aléatoire et l'envoie à l'API | `emiot-simulator` |
| `triage/` | Lit `sensor_raw` et redirige vers `temperature` / `humidity` / `air_quality` | `emiot-triage` |
| `services/` | Détecte les anomalies et enregistre dans MongoDB (une seule image, le type est choisi par `TYPE`) | `emiot-service` |
| `frontend/` | Dashboard web (nginx) | `emiot-front` |

### Workflow data

simul -> api -> **sensor_raw** -> le triage lit la queue **sensor_raw** puis redirige entre les queues : *temperature / humidity / air_quality* -> les services enregistrent dans MongoDB

---

# Lancer en local avec Docker

Les commandes `docker build` sont à lancer depuis le dossier du microservice.

>[!NOTE]
> `host.docker.internal` permet de joindre le localhost du PC et pas celui du conteneur.

>[!WARNING]
> Sur Linux, `host.docker.internal` n'existe pas par défaut : il faut ajouter `--add-host=host.docker.internal:host-gateway` à chaque `docker run`.

## RabbitMQ

```bash
docker run --rm --name rabbitmq -p 5672:5672 -p 15672:15672 -e RABBITMQ_DEFAULT_USER=User -e RABBITMQ_DEFAULT_PASS=password rabbitmq:4-management
```

- *-e RABBITMQ_DEFAULT_USER=User -e RABBITMQ_DEFAULT_PASS=password* -> crée un utilisateur RabbitMQ avec name : User et mdp : password
- Interface de gestion : http://localhost:15672

## MongoDB

```bash
docker run --rm --name mongo -p 27017:27017 mongo:8
```

## API

```bash
docker build . -t api
docker run --rm --name api -p 5001:5001 -e RABBITMQ_HOST=host.docker.internal -e RABBITMQ_PORT=5672 -e RABBITMQ_USER=User -e RABBITMQ_PASSWORD=password -e MONGO_URI=mongodb://host.docker.internal:27017/ api
```

- *-p 5001:5001* -> relie le port 5001 du conteneur au port 5001 du PC (le simulateur envoie sur le port 5001)

Test avec `curl` :

```bash
curl -X POST http://localhost:5001/api/events -H "Content-Type: application/json" \
  -d '{"sensor_id": "sensor-001", "type": "temperature", "value": 24.5, "unit": "celsius", "timestamp": "2026-12-13T15:30:00Z"}'
curl "http://localhost:5001/api/measurements?type=temperature&limit=10"
curl "http://localhost:5001/api/alerts"
```

## Triage

```bash
docker build . -t triage
docker run --rm --name triage -e RABBITMQ_HOST=host.docker.internal -e RABBITMQ_USER=User -e RABBITMQ_PASSWORD=password triage
```

## Services

Une seule image pour les trois services : `TYPE` choisit la queue lue, `MIN_VALUE` / `MAX_VALUE` les seuils d'anomalie.

```bash
docker build . -t service
docker run --rm --name temp_service -e RABBITMQ_HOST=host.docker.internal -e RABBITMQ_USER=User -e RABBITMQ_PASSWORD=password -e URL_DB=host.docker.internal -e TYPE=temperature -e MIN_VALUE=-50 -e MAX_VALUE=50 service
docker run --rm --name humidity_service -e RABBITMQ_HOST=host.docker.internal -e RABBITMQ_USER=User -e RABBITMQ_PASSWORD=password -e URL_DB=host.docker.internal -e TYPE=humidity -e MIN_VALUE=0 -e MAX_VALUE=100 service
docker run --rm --name air_service -e RABBITMQ_HOST=host.docker.internal -e RABBITMQ_USER=User -e RABBITMQ_PASSWORD=password -e URL_DB=host.docker.internal -e TYPE=air_quality -e MIN_VALUE=0 -e MAX_VALUE=1000 service
```

## Simulateur

```bash
docker build . -t simulateur
docker run --rm --name run1 -e API_URL=http://host.docker.internal simulateur
```

- *--rm* -> le conteneur est supprimé dès que le code est fini
- *-e API_URL=...* -> adresse de l'API (sans le port : le simulateur envoie sur le port 5001). Valeur par défaut : **http://localhost**

## Frontend

```bash
docker build . -t front
docker run --rm --name front -p 8080:80 front
```

Le frontend appelle l'API avec des adresses relatives (`/api/...`). Sur le cluster, c'est l'HTTPRoute qui envoie `/api` vers le service `api` ; en local seul, le dashboard s'affiche sans données.

---

# Construire et pousser les images dans Google Artifact Registry

Dépôt utilisé : `europe-west1-docker.pkg.dev/polytech-dijon/polytech-dijon`

## 1. Authentification (une seule fois)

```bash
gcloud auth login
gcloud auth configure-docker europe-west1-docker.pkg.dev
```

## 2. Build et push

Depuis le dossier `application/` :

```bash
REGISTRY=europe-west1-docker.pkg.dev/polytech-dijon/polytech-dijon
TAG=v1

docker build -t $REGISTRY/emiot-api:$TAG       ./api
docker build -t $REGISTRY/emiot-simulator:$TAG ./event_simulator
docker build -t $REGISTRY/emiot-triage:$TAG    ./triage
docker build -t $REGISTRY/emiot-service:$TAG   ./services
docker build -t $REGISTRY/emiot-front:$TAG     ./frontend

docker push $REGISTRY/emiot-api:$TAG
docker push $REGISTRY/emiot-simulator:$TAG
docker push $REGISTRY/emiot-triage:$TAG
docker push $REGISTRY/emiot-service:$TAG
docker push $REGISTRY/emiot-front:$TAG
```

## 3. Mettre à jour le cluster

Pour une nouvelle version, changer `TAG` (ex : `v2`), refaire build + push, mettre à jour le champ `image:` dans le manifest de `kubernetes/` puis, depuis la racine du dépôt :

```bash
kubectl apply -f kubernetes/
```

Vérifier les images présentes dans le registry :

```bash
gcloud artifacts docker images list europe-west1-docker.pkg.dev/polytech-dijon/polytech-dijon
```
