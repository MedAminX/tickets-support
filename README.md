# tickets-support

**Plateforme de tickets d'incident pour le support informatique d'une université**
Projet d'équipe — Génie Logiciel — Sujet n° 12

**Équipe :**
- **Ghrairi Med Amin** (`MedAminX` — Étudiant 1 : Implémentation Service/API/SQLite & intégration)
- **Guesmi Farah** (`farah529` — Étudiant 2 : Tests des 25 exemples)
- **Aidi Yassmine** (`Aydi Yasmine` — Étudiant 3 : Tests des 13 critères d'acceptation)
- **Noumi Raed** (`Raednoumi` — Étudiant 4 : Infrastructure de test, fixtures & CI GitHub Actions)

---

## 1. État du projet

Le projet couvre l'analyse, la conception et l'implémentation complète de la story principale **US-01 — Ouvrir un ticket et déterminer sa priorité** (TP4).

- **Implémentation fonctionnelle (`app/`) :** API REST (`FastAPI`), logique métier dans le Service (`TicketService`), persistance `SQLite` via `TicketRepository`.
- **Tests automatisés (`tests/`) :** **60 tests passés, 3 tests ignorés (`skipped`)** avec raisons explicites pour les cas « À confirmer » (exemples 12, 13 et 14).
- **Intégration continue :** workflow GitHub Actions (`.github/workflows/tests.yml`) exécutant `pytest` automatiquement sur Python `3.12` à chaque `push` et `pull_request` — statut **vert** sur `feature/tp4-us01`.
- **Les autres stories (US-02 à US-16)** restent au stade d'analyse/conception (documentation UML et contrat OpenAPI pour US-02 et US-08).

---

## 2. Installation, exécution et tests

### Prérequis
- **Python 3.12** (ou compatible 3.12.x)
- **Git**

### Installation (environnement virtuel isolé)

**Sur Windows (PowerShell) :**
```powershell
git clone https://github.com/MedAminX/tickets-support.git
cd tickets-support
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

**Sur Linux / macOS :**
```bash
git clone https://github.com/MedAminX/tickets-support.git
cd tickets-support
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

### Lancer la suite de tests (`pytest`)

```bash
# Windows (PowerShell)
.\.venv\Scripts\python.exe -m pytest -v

# Linux / macOS
.venv/bin/pytest -v
```

**Résultat attendu sur `feature/tp4-us01` (`7da1f0f`) :**
- `60 passed, 3 skipped` (`tests/test_us01_criteres.py` : **16 passed** ; `tests/test_us01_exemples.py` : **44 passed, 3 skipped**).
- Les 3 tests `skipped` correspondent aux exemples **12 (`NQ-01`)**, **13 (`NQ-02`)** et **14 (`QO-06`)**, marqués « À confirmer » dans la story.
- Les tests utilisent une base SQLite `:memory:` isolée et une horloge déterministe (année `2028`) : **aucune base réelle ni dépendance à l'heure système**.

---

## 3. Architecture et organisation du dépôt

Les opérations suivent l'architecture en couches définie par les diagrammes de séquence :

```text
API (app/main.py) → TicketService (app/service.py) → TicketRepository (app/depot.py) → SQLite
```

```text
tickets-support/
├── README.md
├── pytest.ini                           # Configuration pytest (pythonpath=., testpaths=tests, addopts=-ra)
├── requirements.txt                     # Dépendances épinglées (FastAPI, pytest, httpx2, Pydantic...)
├── .gitignore
├── .github/
│   └── workflows/
│       └── tests.yml                    # Workflow GitHub Actions (Python 3.12, pip install, pytest)
├── app/
│   ├── __init__.py
│   ├── modeles.py                       # Modèles métier et schémas Pydantic alignés sur OpenAPI
│   ├── depot.py                         # Repository SQLite (demandeurs, équipements, historique, tickets)
│   ├── service.py                       # Règles métier US-01 dans l'ordre du diagramme de séquence
│   └── main.py                          # Route FastAPI POST /tickets (sans logique métier)
├── tests/
│   ├── conftest.py                      # Fixtures isolées : repository, clock, ticket_service, client
│   ├── test_us01_exemples.py            # Traçabilité des 25 exemples (test_regle & test_contrat)
│   └── test_us01_criteres.py            # Tests Given/When/Then des 13 critères d'acceptation
├── docs/
│   ├── exigences.md                     # Exigences v2, règles métier, hors périmètre, questions ouvertes
│   ├── backlog.md                       # Product Backlog priorisé (16 stories)
│   ├── questions-client.md              # 28 questions envoyées au client
│   ├── responses.md                     # Réponses du client (R1 à R14)
│   ├── stories/                         # 16 User Stories (US-01 à US-16)
│   ├── modeles/                         # Diagrammes UML (.drawio.png)
│   └── api/
│       ├── openapi.yaml                 # Contrat d'API (OpenAPI 3.0.3 — inchangé au TP4)
│       └── openapi-preview.png
└── tp/
    └── TP1.md                           # Livrable du TP1
```

---

## 4. Contexte et objectifs

Le service informatique d'une université (5 techniciens, un chef de service, environ 900 employés) reçoit trop de demandes par téléphone et par courriel, et en perd une partie. Il souhaite une plateforme de tickets d'incident.

Dans ce projet, l'enseignant joue le rôle du client. L'équipe n'invente pas les règles du client : tout ce que la demande ne dit pas devient une question (`docs/questions-client.md`), et seules les réponses du client (`docs/responses.md`, R1 à R14) fondent les règles.

**Priorité exprimée par le client (R8) :** ouvrir un ticket avec la bonne priorité et la bonne échéance, et savoir lesquels sont en retard.

**Hors périmètre de la version 1 (décisions du client) :** la base de connaissances (R14, conservée au backlog en *Won't*) et l'ouverture de tickets par les étudiants (R1).

---

## 5. Acteurs principaux

| Acteur | Rôle dans le système | Source |
| --- | --- | --- |
| **Employé** (personnel de l'université) | Ouvre, consulte, annule et commente ses tickets. | R1, R3, R11 |
| **Technicien** | Prend en charge les tickets, corrige leur priorité d'un niveau au plus, les commente, les marque résolus. | R6, R11 |
| **Chef de service** | Attribue et réattribue les tickets, fixe n'importe quelle priorité, consulte les statistiques (seul à les voir). | R6, R11, R12 |

Les étudiants n'utilisent pas la plateforme : ils passent par le secrétariat de leur département (R1). Le rôle autorisé à consulter les tickets en retard n'est pas confirmé : le chef de service est retenu à titre **provisoire** (QO-16).

---

## 6. Contrat d'API (`docs/api/openapi.yaml`)

Contrat **OpenAPI 3.0.3**, intitulé « Gestion des tickets d'incident » :

| Opération | Story | État TP4 | Succès | Refus |
| --- | --- | --- | --- | --- |
| `POST /tickets` (`ouvrirTicket`) | US-01 | **Implémentée & testée** | `201 Created` + `Ticket` | `400 Bad Request` + `Erreur` |
| `GET /tickets/{numero}` (`consulterTicket`) | US-02 | Spécifiée | `200 OK` + `Ticket` | `400` (à confirmer, QO-04) |
| `POST /tickets/{numero}/resolution` (`marquerTicketResolu`) | US-08 | Spécifiée | `200 OK` + `Ticket` | `400` (à confirmer, QO-07, QO-23) |

---

## 7. Exigences, règles métier et User Stories

Le fichier [`docs/exigences.md`](docs/exigences.md) (version 2) regroupe **26 exigences fonctionnelles** (`REQ-F-01a` à `REQ-F-12`), **2 exigences non fonctionnelles** (`REQ-NF-01`, `REQ-NF-02`), **27 règles métier** (`RM-01` à `RM-27`) et les tables de traçabilité.

Le [backlog](docs/backlog.md) contient **16 User Stories** (`docs/stories/`). Pour le TP4, la story principale [**US-01**](docs/stories/US-01-ouvrir-un-ticket.md) est implémentée et couverte par :
- **`RM-01` à `RM-03`**, **`RM-04`** (refus étudiant, exemple 11), **`RM-10`**, **`RM-11`**, **`RM-14` à `RM-17`**, **`RM-19`**, **`RM-20`**, **`RM-21`**.
- **25 exemples** dans `tests/test_us01_exemples.py` (22 exécutés et passés ; 3 ignorés : 12, 13, 14).
- **13 critères d'acceptation** dans `tests/test_us01_criteres.py` (16 tests exécutés et passés).

---

## 8. Questions ouvertes et hypothèses (non tranchées)

Aucune décision client n'a été inventée lors de l'implémentation de US-01 :

| Question | Sujet | Traitement dans le TP4 |
| --- | --- | --- |
| **QO-04** | Mécanisme d'authentification et d'identification du demandeur | Identité injectée en interne via `get_demandeur_id` (convention de test uniquement, absente du JSON public `DemandeTicket`). |
| **QO-07** | Valeur exacte du statut initial et liste des statuts | Valeur technique de test `STATUT_DE_TEST = "statut-de-test"` ; aucune valeur métier imposée. |
| **QO-13** | Jours fériés et fermetures exceptionnelles | Aucun calendrier de jours fériés modélisé (exemples 15–25 sans jour férié). |
| **NQ-01** | Comportement si aucun impact n'est choisi (exemple 12) | Test marqué `pytest.skip` avec raison explicite. |
| **NQ-02** | Numéro d'inventaire `INV-9999` absent du registre (exemple 13) | Test marqué `pytest.skip` avec raison explicite. |
| **QO-06** | Ouverture par un technicien pour un employé (exemple 14) | Test marqué `pytest.skip` avec raison explicite. |

Les hypothèses **`HYP-01` à `HYP-07`** et **`H-US01-a` à `H-US01-c`** (notamment `HYP-05` : lecture calendaire de « moins de 30 jours », et `HYP-06` : pas de `RM-20` sans équipement) restent provisoires.

---

## 9. Livrables antérieurs

| Livrable | Fichier |
| --- | --- |
| TP1 : problème, parties prenantes, objectifs, périmètre, premières exigences | [`tp/TP1.md`](tp/TP1.md) |
| Questions pour le client (28 questions) | [`docs/questions-client.md`](docs/questions-client.md) |
| Réponses du client (R1 à R14) | [`docs/responses.md`](docs/responses.md) |