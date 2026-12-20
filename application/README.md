# Simulateur : 

```bash
1. docker build . -t simulateur
2. docker run --rm  --name run1 -e API_URL=http://host.docker.internal simulateur
```

- *--rm* -> instance du container supprimer des le code fini
- *-e API_URL=...* -> variable environemnt pour ip de l'api

>[!NOTE] 
>http://host.docker.internal -> permet de recup le localhost du pc et pas du conteneur

>[!WARNING]
> Sur linux il faut remplacer ca : ```host.docker.internal``` par -> ```-add-host=host.docker.internal:host-gateway```

>Si on met pas de API_URL valeur de base a **http://localhost**

---

# API :

```bash
1. docker build . -t api
2. docker run -p 5001:5001 --rm  --name api api
```

- *-p 5001:5001* -> on relie le port 5001 du conteneur et le port 5001 du pc (car le simul envoi sur le port 5001 du pc)

