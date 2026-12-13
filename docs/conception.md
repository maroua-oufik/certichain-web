# CertiChain – Conception (version 1.1)

Ce fichier explique **comment CertiChain est construite**.
Les schémas sont écrits en Mermaid : GitHub les dessine automatiquement.

---

## 1. Les quatre couches

CertiChain est rangée en **quatre couches**. Chacune a un seul rôle.

```mermaid
flowchart LR
    U["Utilisateur<br/>(navigateur)"] -->|"1. demande une page"| F["FRONTEND<br/>les pages HTML<br/>dossier templates/"]
    F -->|"2. transmet la demande"| B["BACKEND<br/>le programme Python<br/>fichier app.py"]
    B -->|"3. lit ou enregistre"| D[("DONNÉES<br/>la base Redis")]
    O["DEVOPS<br/>Git, GitHub, Docker,<br/>Kubernetes, pipeline"] -.->|"construit et déploie"| F
    O -.-> B
    O -.-> D
```

| Couche | Son rôle, en une phrase | Où dans le projet |
| --- | --- | --- |
| Frontend | ce que l'utilisateur **voit** | `templates/` |
| Backend | ce qui **décide** quoi faire | `app.py` |
| Données | ce qui **garde** les attestations | Redis |
| DevOps | ce qui **emballe et livre** l'application | Git, Docker, Kubernetes |

---

## 2. Qui utilise CertiChain ? (cas d'utilisation)

Deux personnes utilisent l'application. Chaque ovale est un **service rendu**.

```mermaid
flowchart LR
    E(("L'école")) --> C1(["Émettre une attestation"])
    E --> C2(["Voir la liste des attestations"])
    V(("Un employeur<br/>ou un visiteur")) --> C3(["Vérifier qu'une attestation est vraie"])
    E -.-> C4(["Se connecter<br/>(arrive au TP 3)"])
```

---

## 3. L'objet principal : l'attestation (diagramme de classes)

Une attestation contient **6 informations**.

```mermaid
classDiagram
    class Attestation {
        +identifiant : CC-2026-0001
        +nom : Salma Bennani
        +formation : Cloud, DevOps et DevSecOps
        +date_fin : 2026-12-20
        +mention : Bien
        +emise_le : 07/12/2026 10:30
    }
```

L'**identifiant** est fabriqué par l'application ; la **date d'émission** aussi.
Les 4 autres informations viennent du formulaire `/emettre`.

---

## 4. Où sont rangées les données ? (modèle Redis)

Redis range tout sous forme de **clé → valeur**. CertiChain utilise 3 sortes de clés :

| Clé | Type | Exemple de contenu | À quoi elle sert |
| --- | --- | --- | --- |
| `compteur:attestations` | nombre (string) | `3` | savoir quel numéro donner à la prochaine attestation |
| `attestations` | liste (list) | `CC-2026-0003, CC-2026-0002, CC-2026-0001` | afficher la liste, la plus récente en premier |
| `attestation:CC-2026-0001` | fiche (hash) | `nom = Salma Bennani`, `mention = Bien`… | garder toutes les informations d'**une** attestation |

Quand l'école émet une attestation, `app.py` fait 3 choses dans l'ordre :
1. `INCR` : ajoute 1 au compteur → numéro `0004` ;
2. `HSET` : crée la fiche `attestation:CC-2026-0004` ;
3. `LPUSH` : ajoute `CC-2026-0004` en tête de la liste.

---

## 5. Qui fait quoi dans app.py ? (MVC)

MVC range le code en **trois rôles**. Tout reste dans `app.py` : on a seulement marqué les rôles avec des commentaires `[MVC]`.

| Rôle | Il s'occupe de… | Dans CertiChain |
| --- | --- | --- |
| **Modèle** | les données | `db = redis.Redis(...)` et les appels `db.…` |
| **Vue** | l'affichage | `render_template(...)` et les fichiers de `templates/` |
| **Contrôleur** | recevoir la demande et décider | les fonctions sous `@app.route` : `emettre()`, `liste()`, `verifier()`… |

---

## 6. Que se passe-t-il quand on vérifie une attestation ? (diagramme de séquence)

On lit le schéma **de haut en bas** : chaque flèche est un message, dans l'ordre.

```mermaid
sequenceDiagram
    autonumber
    actor N as Visiteur
    participant C as Contrôleur<br/>verifier() dans app.py
    participant M as Modèle<br/>Redis
    participant V as Vue<br/>verifier.html
    N->>C: ouvre /verifier/CC-2026-0001
    C->>M: « donne-moi la fiche CC-2026-0001 »
    M-->>C: la fiche, ou rien
    alt la fiche existe
        C->>V: afficher les informations
        V-->>N: « Attestation trouvée » (code 200)
    else rien trouvé
        C->>V: afficher le message d'erreur
        V-->>N: « Attestation inconnue » (code 404)
    end
```
