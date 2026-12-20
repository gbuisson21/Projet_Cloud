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
