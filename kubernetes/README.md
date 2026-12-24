# Kubernetes

Les manifests déploient RabbitMQ et MongoDB dans le namespace `gaspard-arthur`.
Leurs Services sont internes au cluster (`ClusterIP`).

## Préparer RabbitMQ

Le manifeste RabbitMQ lit ses identifiants depuis un Secret Kubernetes. A créer
une fois avant d'appliquer les manifests :

```bash
kubectl create secret generic rabbitmq-auth \
  --from-literal=username=emiot \
  --from-literal=password="$(openssl rand -hex 24)" \
  --namespace=gaspard-arthur
```

Ne pas stocker ce Secret ni le mot de passe dans Git. Les futurs Deployments
connectés à RabbitMQ devront lire les mêmes clés `username` et `password`.

## Déployer et vérifier

Depuis la racine du dépôt :

```bash
kubectl apply -f kubernetes/
kubectl get deployments,pods,services --namespace=gaspard-arthur
```

Les applications du namespace peuvent joindre RabbitMQ à `rabbitmq:5672` et
MongoDB à `mongodb:27017`. Le port de gestion RabbitMQ (`15672`) n'est pas
exposé hors du cluster.
