# models/attestation.py : le MODÈLE — les données d'une attestation et tout ce qui touche à Redis
import os                                  # lire REDIS_HOST
from dataclasses import asdict, dataclass  # dataclass : une classe qui sert à porter des données
from datetime import date, datetime        # l'année en cours, la date et l'heure

import redis                               # la base de données

# --- La connexion à Redis : seul le Modèle parle à la base ---
db = redis.Redis(
    host=os.getenv("REDIS_HOST", "localhost"),  # "redis" dans Compose et Kubernetes
    port=6379,
    decode_responses=True,                 # du texte plutôt que des octets
    socket_connect_timeout=1,              # abandonner après 1 seconde
)


@dataclass
class Attestation:
    """Une attestation : exactement les 6 champs du diagramme de classes."""
    identifiant: str
    nom: str
    formation: str
    date_fin: str
    mention: str
    emise_le: str

    # --- Créer : INCR (compteur), HSET (fiche), LPUSH (liste) ---
    @staticmethod
    def creer(nom, formation, date_fin, mention):
        numero = db.incr("compteur:attestations")                     # 1, 2, 3...
        attestation = Attestation(
            identifiant=f"CC-{date.today().year}-{numero:04d}",        # ex. CC-2026-0001
            nom=nom,
            formation=formation,
            date_fin=date_fin,
            mention=mention,
            emise_le=datetime.now().strftime("%d/%m/%Y %H:%M"),
        )
        db.hset(f"attestation:{attestation.identifiant}", mapping=asdict(attestation))  # la fiche
        db.lpush("attestations", attestation.identifiant)              # en tête de la liste
        return attestation

    # --- Trouver une attestation par son identifiant (None si elle n'existe pas) ---
    @staticmethod
    def trouver(identifiant):
        champs = db.hgetall(f"attestation:{identifiant}")              # {} si la clé n'existe pas
        return Attestation(**champs) if champs else None

    # --- Lister toutes les attestations, la plus récente d'abord ---
    @staticmethod
    def lister():
        identifiants = db.lrange("attestations", 0, -1)
        return [a for a in (Attestation.trouver(i) for i in identifiants) if a]

    # --- Supprimer une attestation (fiche + identifiant dans la liste) ---
    @staticmethod
    def supprimer(identifiant):
        db.delete(f"attestation:{identifiant}")
        db.lrem("attestations", 0, identifiant)
