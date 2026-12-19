# extensions.py : les protections partagées par toute l'application (créées ici, branchées dans app.py)
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_wtf.csrf import CSRFProtect

csrf = CSRFProtect()                                   # faille 6 : jeton anti-CSRF dans chaque formulaire POST
limiter = Limiter(key_func=get_remote_address,         # faille 5 : compter les essais par adresse IP
                  storage_uri="memory://")             # compteurs en mémoire (suffisant pour ce TP)
