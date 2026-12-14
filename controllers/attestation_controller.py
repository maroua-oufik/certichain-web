# controllers/attestation_controller.py : le CONTRÔLEUR — reçoit chaque requête, demande au Modèle, choisit la Vue
import redis
from flask import Blueprint, redirect, render_template, request, url_for

from models.attestation import Attestation   # le Modèle

# Un Blueprint regroupe des routes ; app.py le branche sur l'application
attestation_bp = Blueprint("attestation", __name__)


@attestation_bp.route("/")
def accueil():
    return redirect(url_for("attestation.liste"))          # nom complet : blueprint.fonction


@attestation_bp.route("/emettre", methods=["GET", "POST"])
def emettre():
    if request.method == "POST":
        Attestation.creer(                                  # le Modèle enregistre
            nom=request.form["nom"],
            formation=request.form["formation"],
            date_fin=request.form["date_fin"],
            mention=request.form["mention"],
        )
        return redirect(url_for("attestation.liste"))
    return render_template("emettre.html")                  # la Vue : le formulaire


@attestation_bp.route("/attestations")
def liste():
    return render_template("attestations.html", attestations=Attestation.lister())


@attestation_bp.route("/verifier/<identifiant>")
def verifier(identifiant):
    attestation = Attestation.trouver(identifiant)          # None si inconnue
    code = 200 if attestation else 404
    return render_template("verifier.html", identifiant=identifiant, attestation=attestation), code


@attestation_bp.route("/health")
def health():
    return {"status": "ok"}


@attestation_bp.app_errorhandler(redis.exceptions.ConnectionError)
def redis_indisponible(erreur):
    return render_template("erreur.html"), 503
