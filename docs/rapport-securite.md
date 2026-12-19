# Rapport de sécurité – CertiChain

## Partie 4 – Tests manuels d'attaque (avant correction)

| Test                                  | Ce qui s'est passé                   | Faille OWASP Top 10                         |
| ------------------------------------- | ------------------------------------ | ------------------------------------------- |
| Mot de passe lu dans le code          | `admin123` et `dev` visibles         | A02 Défaillances cryptographiques (secrets) |
| Nom `<script>alert(1)</script>`       | Script exécuté sur /admin            | A03 Injection (XSS)                         |
| URL /admin/supprimer/… sans connexion | Attestation CC-2026-0001 supprimée   | A01 Contrôle d'accès défaillant             |
| 11 mauvais mots de passe de suite     | Aucun blocage (toujours 200)         | A07 Défaillances d'authentification         |
| `docker compose logs web`             | Debug mode: on, Debugger PIN visible | A05 Mauvaise configuration de sécurité      |

## Partie 5 – Alertes SAST (avant correction)

Classées de la plus grave à la moins grave.

| Outil   | Règle                                     | Fichier : ligne                   | Gravité  | Faille                   |
| ------- | ----------------------------------------- | --------------------------------- | -------- | ------------------------ |
| Semgrep | dockerfile.security.missing-user          | Dockerfile:33                     | Blocking | Conteneur en root (TP 4) |
| Bandit  | B201 flask_debug_true                     | app.py:24                         | High     | 4 – Mode debug           |
| Semgrep | debug-enabled                             | app.py:24                         | Warning  | 4 – Mode debug           |
| Semgrep | template-unescaped-with-safe              | views/admin.html:11               | Warning  | 1 – XSS                  |
| Bandit  | B104 hardcoded_bind_all_interfaces        | app.py:24                         | Medium   | Faux positif             |
| Bandit  | B105 hardcoded_password_string 'admin123' | controllers/admin_controller.py:9 | Low      | 3 – Secrets              |
| Bandit  | B105 hardcoded_password_string 'dev'      | app.py:11                         | Low      | 3 – Secrets              |

**B104 (0.0.0.0)** : faux positif. Dans un conteneur, l'application doit écouter sur
toutes les interfaces, sinon Docker ne peut pas lui transmettre les requêtes du port 5000.

**missing-user** : le conteneur tourne en root. Si un attaquant prend le contrôle de
l'application, il a tous les droits dans le conteneur. Correction prévue au TP 4.

## Ce que les outils SAST ne trouvent pas

| Faille                               | Trouvée par les outils ? | Trouvée en partie 4 ? |
| ------------------------------------ | ------------------------ | --------------------- |
| 2 – Suppression sans connexion       | Non                      | Oui                   |
| 5 – Essais de mot de passe illimités | Non                      | Oui                   |
| 6 – Pas de jeton CSRF                | Non (voir ZAP, partie 6) | Non                   |

## Partie 6 – Alertes DAST avec OWASP ZAP 2.17.1 (avant correction)

Bilan : High 0 · Medium 3 · Low 6 · Informational 3

| Alerte ZAP                                        | Niveau        | Page(s)                    | Faille                   |
| ------------------------------------------------- | ------------- | -------------------------- | ------------------------ |
| Absence of Anti-CSRF Tokens                       | Medium        | /emettre, /admin/connexion | 6 – CSRF                 |
| Content Security Policy (CSP) Header Not Set      | Medium        | toutes                     | Bonus                    |
| Missing Anti-clickjacking Header                  | Medium        | toutes                     | Bonus                    |
| Server Leaks Version Information (Werkzeug/3.1.9) | Low           | toutes                     | 4 – Debug                |
| X-Content-Type-Options Header Missing             | Low           | toutes                     | Bonus                    |
| Permissions Policy Header Not Set                 | Low           | toutes                     | Durcissement             |
| Cross-Origin-Embedder / Opener / Resource-Policy  | Low           | toutes                     | Durcissement             |
| Information Disclosure - Suspicious Comments      | Informational | toutes                     | Commentaire HTML visible |
| Non-Storable / Storable and Cacheable Content     | Informational | plusieurs                  | Information              |

## Bilan : qui trouve quoi ?

| Faille                         | Tests manuels | SAST (Semgrep, Bandit) | DAST (ZAP) |
| ------------------------------ | ------------- | ---------------------- | ---------- |
| 1 – XSS                        | Oui           | Oui                    | Non        |
| 2 – Suppression sans connexion | Oui           | Non                    | Non        |
| 3 – Secrets dans le code       | Oui           | Oui                    | Non        |
| 4 – Mode debug                 | Oui           | Oui                    | Oui        |
| 5 – Essais illimités           | Oui           | Non                    | Non        |
| 6 – Pas de jeton CSRF          | Non           | Non                    | Oui        |

Aucune méthode ne trouve tout : il faut les combiner.

## Partie 8 – Comparaison avant / après

| Outil   | Avant                               | Après                                                   |
| ------- | ----------------------------------- | ------------------------------------------------------- |
| Bandit  | 4 alertes (High 1, Medium 1, Low 2) | No issues identified                                    |
| Semgrep | 13 findings                         | 12 findings : configuration (Dockerfile, k8s, pipeline) |
| ZAP     | Medium 3 · Low 6 · Info 3           | Medium 2 · Low 5 · Info 4                               |

| Faille                         | Avant                        | Après                         | Commit  |
| ------------------------------ | ---------------------------- | ----------------------------- | ------- |
| 1 – XSS                        | Script exécuté               | Texte échappé                 | f581187 |
| 2 – Suppression sans connexion | CC-2026-0001 supprimée       | 405 Method Not Allowed        | f581187 |
| 3 – Secrets dans le code       | admin123 et dev dans le code | Dans .env, hors de Git        | f581187 |
| 4 – Mode debug                 | Werkzeug, Debugger PIN       | Gunicorn                      | f581187 |
| 5 – Essais illimités           | 11 essais sans blocage       | 429 au 6e essai               | f581187 |
| 6 – Pas de jeton CSRF          | Formulaires sans jeton       | Jeton présent, 400 sans jeton | f581187 |

Restent pour le TP 4 : conteneur en root, sécurité des Pods Kubernetes, épinglage des actions GitHub.
