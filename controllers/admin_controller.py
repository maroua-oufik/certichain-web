# controllers/admin_controller.py : l'espace administrateur de CertiChain (version corrigée)
import hmac
import os
from functools import wraps

from flask import Blueprint, redirect, render_template, request, session, url_for

from extensions import limiter
from models.attestation import Attestation

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")   # toutes les adresses commencent par /admin

ADMIN_PASSWORD = os.environ["ADMIN_PASSWORD"]                   # faille 3 : lu dans le fichier .env, plus dans le code


def connexion_requise(vue):
    """Faille 2 : renvoie vers la page de connexion si l'administrateur n'est pas connecté."""
    @wraps(vue)
    def verifiee(*args, **kwargs):
        if not session.get("admin"):
            return redirect(url_for("admin.connexion"))
        return vue(*args, **kwargs)
    return verifiee


@admin_bp.route("/connexion", methods=["GET", "POST"])
@limiter.limit("5 per minute", methods=["POST"])               # faille 5 : 5 essais par minute au maximum
def connexion():
    erreur = None
    if request.method == "POST":
        if hmac.compare_digest(request.form["mot_de_passe"], ADMIN_PASSWORD):   # comparaison qui ne révèle rien par sa durée
            session.clear()
            session["admin"] = True                             # on retient la connexion dans la session
            return redirect(url_for("admin.tableau"))
        erreur = "Mot de passe incorrect"
    return render_template("admin_connexion.html", erreur=erreur)


@admin_bp.route("/")
@connexion_requise                                              # faille 2 : connexion obligatoire
def tableau():
    return render_template("admin.html", attestations=Attestation.lister())


@admin_bp.route("/supprimer/<identifiant>", methods=["POST"])  # faille 2 : POST seulement, plus de simple lien
@connexion_requise                                              # faille 2 : connexion obligatoire
def supprimer(identifiant):
    Attestation.supprimer(identifiant)
    return redirect(url_for("admin.tableau"))


@admin_bp.route("/deconnexion")
def deconnexion():
    session.clear()                                             # oublie la connexion
    return redirect(url_for("attestation.liste"))
