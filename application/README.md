# Simulateur : 

```bash
1. docker build . -t simulateur
2. docker run --rm  --name run1 -e API_URL=http://host.docker.internal simulateur
```

- *--rm* -> instance du container supprimer des le code fini
- *-e API_URL=...* -> variable environemnt pour ip de l'api

>[!NOTE] 
> -> permet de recup le localhost du pc et pas du conteneur

>[!WARNING]
> Sur linux il faut remplacer ca : ```host.docker.internal``` par -> ```-add-host=host.docker.internal:host-gateway```

>Si on met pas de API_URL valeur de base a **http://localhost**

---

# API :

```bash
1. docker build . -t api
2. docker run -p 5001:5001 -e RABBITMQ_HOST=host.docker.internal -e RABBITMQ_PORT=5672 -e RABBITMQ_USER=User -e RABBITMQ_PASSWORD=password --rm --name api api
```

- *-p 5001:5001* -> on relie le port 5001 du conteneur et le port 5001 du pc (car le simul envoi sur le port 5001 du pc)


# RabbitMQ :

```bash
docker run --name rabbitmq -p 5672:5672 -p 15672:15672 -e RABBITMQ_DEFAULT_USER=User -e RABBITMQ_DEFAULT_PASS=password rabbitmq:4-management
```

- *-e RABBITMQ_DEFAULT_USER=User -e RABBITMQ_DEFAULT_PASS=password* -> creer un user rabbitMQ avec name: User et mdp: password



# Triage :

```bash
1. docker build . -t triage
2. docker run --rm --name triage -e RABBITMQ_HOST=host.docker.internal -e RABBITMQ_USER=User -e RABBITMQ_PASSWORD=password triage
```

### Workflow data
simul -> api -> **sensor_raw** -> triage lis dans la queue **sensor_raw** puis redirige entre les queues : *temperature / humidity/ air_quality*



# Services
## Température
```bash
docker build . -t temp_service
docker run --rm --name temp_service -e RABBITMQ_HOST=host.docker.internal -e RABBITMQ_USER=User -e RABBITMQ_PASSWORD=password temp_service 
```



