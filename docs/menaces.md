# CertiChain – Analyse des menaces (STRIDE)

Version 2.0 · Groupe : <noms des membres du groupe>

Avant de chercher les failles dans le code, on imagine comment un pirate pourrait attaquer CertiChain.
STRIDE donne six questions, une par lettre. Pour chacune : une menace concrète, sa gravité et une protection.

## 1. Ce qu'on protège

| Élément | Pourquoi il compte |
| --- | --- |
| Les attestations (Redis) | Une fausse attestation ou une attestation effacée détruit la confiance |
| L'espace administrateur (`/admin`) | Il permet de supprimer des attestations |
| Les secrets (`SECRET_KEY`, mot de passe admin, jeton Docker Hub) | Celui qui les a peut tout faire |
| La page publique `/verifier` | C'est elle qu'un employeur consulte |

## 2. Le tableau STRIDE

| Lettre | Menace pour CertiChain | Gravité | Protection |
| --- | --- | --- | --- |
| S – Usurpation (Spoofing) | Se faire passer pour l'administrateur en devinant son mot de passe (essais en boucle) | Haute | Mot de passe solide dans `.env`, limite de 5 essais par minute |
| T – Falsification (Tampering) | Créer une fausse attestation en envoyant le formulaire depuis un autre site (CSRF) | Haute | Jeton anti-CSRF dans chaque formulaire |
| R – Répudiation (Repudiation) | Supprimer une attestation puis nier l'avoir fait | Moyenne | Journal des actions de l'administrateur (qui, quoi, quand) |
| I – Fuite d'information (Information disclosure) | Lire le mot de passe ou la `SECRET_KEY` dans le code sur GitHub, ou le code via le mode debug | Haute | Secrets dans `.env` (hors de Git), serveur de production sans debug |
| D – Déni de service (Denial of service) | Envoyer des milliers de requêtes pour bloquer le site | Moyenne | Limite de requêtes, plusieurs Pods derrière un Service (TP 2) |
| E – Élévation de privilège (Elevation of privilege) | Supprimer une attestation sans être administrateur (adresse /admin/supprimer tapée à la main) | Haute | Connexion obligatoire sur chaque route admin, suppression en POST |

## 3. Les deux questions

- **Créer une fausse attestation ?** Par un formulaire piégé sur un autre site (CSRF), ou en volant la session de l'administrateur avec un script (XSS).
- **Supprimer une vraie ?** En appelant directement `/admin/supprimer/<identifiant>`, sans connexion, ou en devinant le mot de passe.

## 4. Bilan

Quatre menaces hautes : S, T, I et E. Ce sont elles qu'on vérifie en priorité dans les parties 4 à 8.
