# app.py : le point d'entrée — crée l'application et assemble Modèle, Vue et Contrôleur
import os
import socket

from flask import Flask

from controllers.attestation_controller import attestation_bp   # le CONTRÔLEUR
from controllers.admin_controller import admin_bp

app = Flask(__name__, template_folder="views")   # les VUES sont rangées dans views/
app.register_blueprint(attestation_bp)           # branche les routes du contrôleur
app.register_blueprint(admin_bp)


# --- Informations affichées en bas de chaque page ---
@app.context_processor
def infos():
    return {"version": os.getenv("APP_VERSION", "dev"), "machine": socket.gethostname()}
