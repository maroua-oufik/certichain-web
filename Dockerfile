# Dockerfile : la « recette » qui fabrique l'image de CertiChain

# 1. Image de départ : Python 3.12 officiel, version « slim » (allégée, donc plus petite)
FROM python:3.12-slim

# 2. Dossier de travail dans le conteneur : toutes les commandes suivantes s'exécutent dans /app
WORKDIR /app

# 3. Copier d'abord la liste des bibliothèques seule (le point "." = le dossier courant, /app)
COPY requirements.txt .

# 4. Installer les bibliothèques (Flask, Redis) ; --no-cache-dir évite de garder des fichiers inutiles
#    Cette étape est mise en cache : elle n'est refaite que si requirements.txt change
RUN pip install --no-cache-dir -r requirements.txt

# 5. Copier le code, rangé en MVC : le point d'entrée, le Modèle, les Contrôleurs
COPY app.py .
COPY models/ models/
COPY controllers/ controllers/

# 6. Copier les Vues (les pages HTML)
COPY views/ views/

# Version affichée en bas de page (le pipeline y mettra l'identifiant du commit)
ARG VERSION=dev
ENV APP_VERSION=$VERSION

# 7. Indiquer que l'application écoute sur le port 5000 (documentation pour qui lit l'image)
EXPOSE 5000

# 8. Commande lancée au démarrage du conteneur : démarrer Flask
#    --host=0.0.0.0 : accepter les connexions venant de l'extérieur du conteneur (sinon inaccessible)
#    --port=5000    : écouter sur le port 5000
CMD ["flask", "--app", "app", "run", "--host=0.0.0.0", "--port=5000"]
