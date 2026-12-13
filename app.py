# --- Importations : les outils dont l'application a besoin ---
import os                                  # lire les variables d'environnement (ex. REDIS_HOST)
import socket                              # connaître le nom de la machine (le nom du Pod)
from datetime import date, datetime        # obtenir l'année en cours, la date et l'heure

import redis                               # bibliothèque pour parler à la base de données Redis
from flask import Flask, redirect, render_template, request, url_for  # les outils de Flask

# --- Création de l'application et connexion à Redis ---
app = Flask(__name__)                      # crée l'application web Flask
# [MVC] MODÈLE : la connexion à Redis et tous les appels db.* (incr, hset, lpush, lrange, hgetall)
db = redis.Redis(                          # prépare la connexion à Redis
    host=os.getenv("REDIS_HOST", "localhost"),  # adresse de Redis : la variable REDIS_HOST, sinon "localhost"
    port=6379,                             # port standard de Redis
    decode_responses=True,                 # renvoyer du texte lisible au lieu d'octets bruts
    socket_connect_timeout=1,              # abandonner après 1 seconde si Redis ne répond pas
)


# --- Informations affichées en bas de chaque page ---
@app.context_processor
def infos():
    return {"version": os.getenv("APP_VERSION", "dev"), "machine": socket.gethostname()}


# [MVC] CONTRÔLEUR : chaque fonction sous @app.route reçoit une requête et décide quoi faire
# [MVC] VUE : render_template remplit un fichier de templates/ et renvoie la page HTML

# --- Page d'accueil ---
@app.route("/")                            # adresse : http://localhost:5000/
def accueil():
    return redirect(url_for("liste"))      # renvoie directement vers la liste des attestations


# --- Émettre une attestation ---
@app.route("/emettre", methods=["GET", "POST"])  # GET = afficher le formulaire, POST = l'envoyer
def emettre():
    if request.method == "POST":           # le formulaire vient d'être envoyé
        numero = db.incr("compteur:attestations")             # +1 au compteur dans Redis (1, 2, 3...)
        identifiant = f"CC-{date.today().year}-{numero:04d}"  # fabrique l'identifiant, ex. CC-2026-0001
        db.hset(f"attestation:{identifiant}", mapping={       # enregistre l'attestation dans Redis
            "identifiant": identifiant,                       # son identifiant unique
            "nom": request.form["nom"],                       # le nom saisi dans le formulaire
            "formation": request.form["formation"],           # la formation suivie
            "date_fin": request.form["date_fin"],             # la date de fin de formation
            "mention": request.form["mention"],               # la mention choisie
            "emise_le": datetime.now().strftime("%d/%m/%Y %H:%M"),  # date et heure d'émission
        })
        db.lpush("attestations", identifiant)  # ajoute l'identifiant en tête de la liste
        return redirect(url_for("liste"))      # puis affiche la liste
    return render_template("emettre.html")     # sinon (GET) : affiche le formulaire vide


# --- Liste des attestations ---
@app.route("/attestations")                # adresse : http://localhost:5000/attestations
def liste():
    identifiants = db.lrange("attestations", 0, -1)  # récupère tous les identifiants (le plus récent d'abord)
    attestations = [db.hgetall(f"attestation:{i}") for i in identifiants]  # lit le détail de chacune
    return render_template("attestations.html", attestations=attestations)  # les affiche dans la page


# --- Vérifier une attestation (page publique) ---
@app.route("/verifier/<identifiant>")      # adresse : http://localhost:5000/verifier/CC-2026-0001
def verifier(identifiant):
    attestation = db.hgetall(f"attestation:{identifiant}")  # cherche l'attestation dans Redis ({} si absente)
    if not attestation:                                      # rien trouvé
        return render_template("verifier.html", identifiant=identifiant, attestation=None), 404
    return render_template("verifier.html", identifiant=identifiant, attestation=attestation)


# --- Contrôle de santé (servira à Kubernetes au TP 2) ---
@app.route("/health")                      # adresse : http://localhost:5000/health
def health():
    return {"status": "ok"}                # répond "ok" tant que l'application tourne


# --- Si Redis est injoignable ---
@app.errorhandler(redis.exceptions.ConnectionError)  # s'exécute dès qu'une connexion à Redis échoue
def redis_indisponible(erreur):
    return render_template("erreur.html"), 503       # page d'erreur + code 503 (service indisponible)
