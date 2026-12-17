# controllers/admin_controller.py : le CONTRÔLEUR de l'espace administrateur
import hmac
import os
import secrets

from flask import Blueprint, abort, redirect, render_template, request, session, url_for

from models.attestation import Attestation, db

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")

# Mot de passe : variable ADMIN_PASSWORD, sinon mot de passe aléatoire affiché dans les logs
MOT_DE_PASSE = os.getenv("ADMIN_PASSWORD")
if not MOT_DE_PASSE:
    MOT_DE_PASSE = secrets.token_urlsafe(9)
    print(f"Mot de passe administrateur : {MOT_DE_PASSE}", flush=True)


# Clé qui signe la session (exécutée quand app.py branche le blueprint)
@admin_bp.record_once
def configurer(etat):
    etat.app.secret_key = etat.app.secret_key or os.getenv("SECRET_KEY") or secrets.token_hex(32)


# Vérifie le jeton caché des formulaires (protection CSRF)
@admin_bp.before_request
def verifier_jeton():
    if request.method == "POST":
        attendu = session.get("jeton", "")
        if not attendu or not hmac.compare_digest(request.form.get("jeton", "").encode(), attendu.encode()):
            abort(400)
    else:
        session.setdefault("jeton", secrets.token_hex(16))


@admin_bp.route("/connexion", methods=["GET", "POST"])
def connexion():
    erreur = None
    if request.method == "POST":
        saisi = request.form.get("mot_de_passe", "")
        if hmac.compare_digest(saisi.encode(), MOT_DE_PASSE.encode()):
            session["admin"] = True
            return redirect(url_for("admin.tableau"))
        erreur = "Mot de passe incorrect."
    return render_template("admin_connexion.html", erreur=erreur)


@admin_bp.route("/")
def tableau():
    if not session.get("admin"):
        return redirect(url_for("admin.connexion"))
    return render_template("admin.html", attestations=Attestation.lister())


@admin_bp.route("/supprimer/<identifiant>", methods=["POST"])
def supprimer(identifiant):
    if not session.get("admin"):
        abort(403)
    db.delete(f"attestation:{identifiant}")
    db.lrem("attestations", 0, identifiant)
    return redirect(url_for("admin.tableau"))


@admin_bp.route("/deconnexion", methods=["POST"])
def deconnexion():
    session.pop("admin", None)
    return redirect(url_for("attestation.liste"))
