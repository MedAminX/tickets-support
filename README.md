# tickets-support

**Plateforme de tickets d'incident pour le support informatique d'une université**
Projet d'équipe — Génie Logiciel — Sujet n° 12

**Équipe :** Ghrairi Med Amin, Noumi Raed, Aidi Yassmine, Guesmi Farah

---

## 1. État du projet

Le projet est en **phase d'analyse et de conception**. Le dépôt contient uniquement de la documentation : exigences, règles métier, User Stories, backlog, modèles UML et contrat d'API.

**Il n'existe ni code source, ni application exécutable, ni test automatisé.** Il n'y a donc rien à installer ni à lancer : les fichiers se consultent directement (Markdown, images, YAML).

## 2. Contexte et objectifs

Le service informatique d'une université (5 techniciens, un chef de service, environ 900 employés) reçoit trop de demandes par téléphone et par courriel, et en perd une partie. Il souhaite une plateforme de tickets d'incident.

Dans ce projet, l'enseignant joue le rôle du client. L'équipe n'invente pas les règles du client : tout ce que la demande ne dit pas devient une question (`docs/questions-client.md`), et seules les réponses du client (`docs/responses.md`, R1 à R14) fondent les règles.

**Demande initiale :**

- les employés signalent un problème et voient où en est leur demande ;
- les techniciens traitent les tickets ;
- le chef de service gère la répartition du travail et suit l'activité ;
- les problèmes urgents sont résolus rapidement, et certains services ne peuvent pas attendre ;
- les pannes qui reviennent sans cesse sur le même poste passent avant les autres ;
- les techniciens veulent fixer la priorité, les employés veulent indiquer l'urgence (conflit tranché par le client, R13) ;
- la plateforme doit être disponible et réactive.

**Priorité exprimée par le client (R8) :** ouvrir un ticket avec la bonne priorité et la bonne échéance, et savoir lesquels sont en retard.

**Hors périmètre de la version 1 (décisions du client) :** la base de connaissances (R14, conservée au backlog en *Won't*) et l'ouverture de tickets par les étudiants (R1).

## 3. Acteurs principaux

| Acteur | Rôle dans le système | Source |
| --- | --- | --- |
| **Employé** (personnel de l'université) | Ouvre, consulte, annule et commente ses tickets. | R1, R3, R11 |
| **Technicien** | Prend en charge les tickets, corrige leur priorité d'un niveau au plus, les commente, les marque résolus. | R6, R11 |
| **Chef de service** | Attribue et réattribue les tickets, fixe n'importe quelle priorité, consulte les statistiques (seul à les voir). | R6, R11, R12 |

Les étudiants n'utilisent pas la plateforme : ils passent par le secrétariat de leur département (R1). Le rôle autorisé à consulter les tickets en retard n'est pas confirmé : le chef de service est retenu à titre **provisoire** (QO-16).

## 4. Organisation du dépôt

```text
tickets-support/
├── README.md
├── docs/
│   ├── exigences.md                     # Exigences v2, règles métier, hors périmètre, questions ouvertes, traçabilité
│   ├── backlog.md                       # Product Backlog priorisé (16 stories)
│   ├── questions-client.md              # 28 questions envoyées au client
│   ├── responses.md                     # Réponses du client (R1 à R14)
│   ├── stories/                         # 16 User Stories, un fichier par story (US-01 à US-16)
│   ├── modeles/
│   │   ├── cas-utilisation.drawio.png
│   │   ├── domaine.drawio.png
│   │   ├── sequence-US-01.drawio.png
│   │   ├── sequence-US-02.drawio.png
│   │   └── sequence-US-08.drawio.png
│   └── api/
│       ├── openapi.yaml                 # Contrat d'API (OpenAPI 3.0.3)
│       └── openapi-preview.png          # Aperçu de la documentation générée
└── tp/
    └── TP1.md                           # Livrable du TP1
```

Les fichiers `.drawio.png` sont des images normales qui contiennent aussi les données du diagramme : on peut les rouvrir et les modifier dans draw.io.

## 5. Exigences et règles métier

Le fichier [`docs/exigences.md`](docs/exigences.md) (version 2) contient :

- **26 exigences fonctionnelles** (REQ-F-01a à REQ-F-12) et **2 exigences non fonctionnelles** (REQ-NF-01 : disponibilité, REQ-NF-02 : réactivité). Ces deux dernières ne sont pas vérifiables en l'état : le client n'a donné aucune valeur cible (QO-02) ;
- **27 règles métier** (RM-01 à RM-27), qui traduisent les décisions et les valeurs chiffrées du client. Chaque ligne indique sa source (R1 à R14) et si elle est inchangée, modifiée ou nouvelle par rapport au TP1 ;
- la liste de ce qui est **hors périmètre** de la version 1, avec sa source exacte ;
- les **questions ouvertes**, les nouvelles questions issues des stories et les hypothèses à valider (section 8 ci-dessous).

**Les règles métier, par thème :**

| Thème | Règles | Contenu |
| --- | --- | --- |
| Enregistrement et cycle de vie | RM-01 à RM-09 | Ticket enregistré tout de suite avec un numéro ; personnel de l'université seulement ; annulation possible tant que le ticket n'est pas pris en charge ; aucune suppression. |
| Priorité | RM-10 à RM-13 | Trois niveaux (basse, normale, urgente) ; priorité initiale déduite de l'impact ; correction d'un niveau au plus par le technicien ; priorité libre pour le chef de service. |
| Délais et échéance | RM-14 à RM-17 | 4 h, 16 h ou 40 h ouvrées selon la priorité ; heures ouvrées du lundi au vendredi, 8h00–12h00 et 13h00–17h00 ; le délai ne court pas hors des heures ouvrées. |
| Retard | RM-18 | Un ticket non résolu dont l'échéance est dépassée est « en retard » ; résolu à l'heure exacte de l'échéance, il ne l'est pas. |
| Hausses de priorité | RM-19 à RM-21 | +1 niveau pour la scolarité et la direction ; +1 niveau si un ticket a été résolu sur le même équipement moins de 30 jours avant ; une seule hausse au total, jamais au-dessus d'urgente. |
| Droits par rôle | RM-22 à RM-25 | Droits de l'employé, du technicien (RM-23) et du chef de service ; personne ne modifie une échéance à la main. |
| Statistiques | RM-26, RM-27 | Tickets ouverts, résolus et taux de retard par mois et par priorité, tickets résolus par technicien ; réservés au chef de service. |

**Ne pas confondre :**

- un ticket **non résolu** dont l'échéance est dépassée est **en retard** (RM-18) ;
- un ticket **résolu** après son échéance est **« Résolu après échéance »** (US-08). C'est lui qui compte dans le **taux de retard** : tickets résolus après leur échéance ÷ tickets résolus (RM-26).

## 6. User Stories et backlog

Le [backlog](docs/backlog.md) contient **16 User Stories**, une par fichier dans [`docs/stories/`](docs/stories/). Chaque story indique ses exigences, ses règles métier et ses sources, avec ses critères d'acceptation (sauf US-16, reportée) et ses questions ouvertes ; les stories principales contiennent aussi des exemples chiffrés. Six stories sont en *Must* (37,5 %), six en *Should*, trois en *Could*, une en *Won't*.

| ID | Titre | Rôle | Priorité | Prêt ? |
| --- | --- | --- | --- | --- |
| [US-01](docs/stories/US-01-ouvrir-un-ticket.md) | Ouvrir un ticket et déterminer sa priorité (story principale) | Employé | Must | Oui |
| [US-02](docs/stories/US-02-consulter-etat-ticket.md) | Consulter l'état d'avancement de mon ticket | Employé | Must | Non |
| [US-05](docs/stories/US-05-prendre-en-charge-un-ticket.md) | Prendre en charge un ticket | Technicien | Must | Non |
| [US-08](docs/stories/US-08-marquer-un-ticket-resolu.md) | Marquer un ticket comme résolu | Technicien | Must | Oui |
| [US-12](docs/stories/US-12-voir-les-tickets-en-retard.md) | Voir les tickets en retard | Chef de service (provisoire, QO-16) | Must | Non |
| [US-15](docs/stories/US-15-donnees-de-reference.md) | Disposer des employés et des équipements importés | Employé (bénéficiaire) | Must | Non |
| [US-03](docs/stories/US-03-annuler-un-ticket.md) | Annuler mon ticket | Employé | Should | Oui |
| [US-04](docs/stories/US-04-commenter-mon-ticket.md) | Commenter mon ticket | Employé | Should | Non |
| [US-06](docs/stories/US-06-corriger-la-priorite-d-un-ticket.md) | Corriger la priorité d'un ticket à la prise en charge | Technicien | Should | Non |
| [US-07](docs/stories/US-07-commenter-un-ticket-technicien.md) | Commenter un ticket (technicien) | Technicien | Should | Non |
| [US-09](docs/stories/US-09-attribuer-un-ticket.md) | Attribuer un ticket à un technicien | Chef de service | Should | Oui |
| [US-13](docs/stories/US-13-statistiques-mensuelles.md) | Consulter les statistiques mensuelles par priorité | Chef de service | Should | Non |
| [US-10](docs/stories/US-10-reattribuer-un-ticket.md) | Réattribuer un ticket | Chef de service | Could | Non |
| [US-11](docs/stories/US-11-fixer-la-priorite-chef.md) | Fixer la priorité d'un ticket (chef de service) | Chef de service | Could | Non |
| [US-14](docs/stories/US-14-tickets-resolus-par-technicien.md) | Voir le nombre de tickets résolus par technicien | Chef de service | Could | Non |
| [US-16](docs/stories/US-16-base-de-connaissances.md) | Base de connaissances (solutions types) — reportée | Non défini (provisoire) | Won't | Non |

Une story n'est « prête » que si elle a une priorité, au moins deux critères d'acceptation et aucune question ouverte qui empêche de commencer. Quatre stories le sont (US-01, US-03, US-08, US-09) ; la justification de chaque statut est dans le backlog.

## 7. Modèles UML et contrat d'API

### Diagrammes UML (`docs/modeles/`)

| Diagramme | Fichier | Contenu |
| --- | --- | --- |
| Cas d'utilisation | `cas-utilisation.drawio.png` | Trois acteurs (employé, technicien, chef de service) et leurs 13 cas d'utilisation. « Consulter les tickets en retard » est signalé comme provisoire (QO-16). |
| Domaine | `domaine.drawio.png` | Classes Ticket, Commentaire, Employé, Technicien, ChefDeService, Service et Equipement. Ticket et Commentaire sont deux classes indépendantes (0..* commentaires par ticket) ; chaque commentaire a exactement un auteur, employé ou technicien. |
| Séquence US-01 | `sequence-US-01.drawio.png` | Ouvrir un ticket (employé) : vérification de la demande, priorité, hausses, échéance, enregistrement. |
| Séquence US-02 | `sequence-US-02.drawio.png` | Consulter l'état d'un ticket (employé). |
| Séquence US-08 | `sequence-US-08.drawio.png` | Marquer un ticket comme résolu (technicien) : comparaison de la date de résolution et de l'échéance. |

Les trois séquences suivent la même architecture : **API → TicketService → TicketRepository → Base de données**.

### Contrat d'API (`docs/api/openapi.yaml`)

Contrat **OpenAPI 3.0.3**, intitulé « Gestion des tickets d'incident », avec trois opérations documentées. Le fichier `openapi-preview.png` en montre l'aperçu.

| Opération | Story | Succès | Refus |
| --- | --- | --- | --- |
| `POST /tickets` (`ouvrirTicket`) | US-01 | 201 + ticket créé | 400 + message d'erreur |
| `GET /tickets/{numero}` (`consulterTicket`) | US-02 | 200 + ticket | 400 (règle d'accès à confirmer, QO-04) |
| `POST /tickets/{numero}/resolution` (`marquerTicketResolu`) | US-08 | 200 + ticket mis à jour | 400 (règle à confirmer, QO-07 et QO-23) |

Les schémas sont `DemandeTicket`, `Ticket` et `Erreur`. Aucun code 403 ou 404 n'est défini : aucune décision du client ne les justifie à ce stade. Le champ `statut` reste à préciser (QO-07).

## 8. Questions ouvertes importantes

Les questions ouvertes sont listées dans `docs/exigences.md` (section 6 : QO-01 à QO-23, nouvelles questions NQ-01 à NQ-07, hypothèses HYP-01 à HYP-08). **Aucune n'est résolue** : le client n'a pas répondu, et les hypothèses ne sont pas des décisions. Les plus structurantes :

| Question | Sujet |
| --- | --- |
| **QO-04** | Authentification et autorisation : comment l'employé s'identifie-t-il, et ne voit-il que ses propres tickets ? |
| **QO-07** | Liste des statuts d'un ticket, et possibilité de rouvrir ou de clore un ticket résolu. |
| **QO-13** | Jours fériés et fermetures exceptionnelles à exclure des heures ouvrées. |
| **QO-15** | Prise en charge, réattribution, spécialités et charge de travail des techniciens. |
| **QO-23** | Droit de marquer un ticket comme résolu : technicien en charge, n'importe quel technicien, chef de service ? |

Les questions QO-15 et QO-23 sont distinctes : QO-15 porte sur la prise en charge et la réattribution, QO-23 sur le droit de résolution.

## 9. Traçabilité

Chaque élément du dépôt renvoie à sa source :

```text
Demande du client + réponses R1 à R14   (docs/responses.md)
        ↓
Exigences REQ-F / REQ-NF et règles métier RM-01 à RM-27   (docs/exigences.md, section 7 : table de traçabilité)
        ↓
User Stories US-01 à US-16, avec exemples et critères d'acceptation   (docs/stories/, docs/backlog.md)
        ↓
Modèles UML : cas d'utilisation, domaine, séquences US-01, US-02, US-08   (docs/modeles/)
        ↓
Contrat d'API : POST /tickets, GET /tickets/{numero}, POST /tickets/{numero}/resolution   (docs/api/openapi.yaml)
```

- `docs/exigences.md` relie chaque exigence et chaque règle à une réponse du client et à la demande initiale ; il relie aussi chaque réponse aux exigences qui la couvrent.
- Chaque story cite ses exigences (REQ), ses règles (RM) et ses sources (R) ; le backlog reprend ces liens.
- Les diagrammes de séquence et le contrat d'API reprennent les règles des stories US-01, US-02 et US-08, et signalent les questions encore ouvertes qui les concernent.
- Les tests automatisés ne font pas partie de ce dépôt : les critères d'acceptation en sont le point de départ possible, mais aucun test n'est écrit.

## 10. Livrables antérieurs

| Livrable | Fichier |
| --- | --- |
| TP1 : problème, parties prenantes, objectifs, périmètre, premières exigences | [`tp/TP1.md`](tp/TP1.md) |
| Questions pour le client (28 questions) | [`docs/questions-client.md`](docs/questions-client.md) |
| Réponses du client (R1 à R14) | [`docs/responses.md`](docs/responses.md) |
