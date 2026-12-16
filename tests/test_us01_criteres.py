
"""US-01 — Tests des 13 critères d'acceptation.

Responsable : Student 3
Fichier : tests/test_us01_criteres.py

Les critères sont testés à travers l'API HTTP afin de vérifier le
comportement observable de POST /tickets.

Given : préparation du dépôt et de l'identité de test.
When : envoi d'une requête POST /tickets.
Then : vérification du code HTTP et du contenu retourné.

Les dates sont fixes : les tests ne dépendent pas de l'horloge réelle.
"""

from datetime import datetime, timedelta, timezone

import pytest

from app.main import get_demandeur_id, get_ticket_service
from app.service import TicketService


# ---------------------------------------------------------
# CONSTANTES COMMUNES
# ---------------------------------------------------------

TUNIS = timezone(timedelta(hours=1))
STATUT_DE_TEST = "statut-de-test"

SERVICE = "Tout un service bloqué"
POSTE = "Un seul poste bloqué"
GENE = "Gêne ou demande"


def le(mois, jour, heure=9, minute=0):
    """Construit une date fixe dans le fuseau horaire de Tunis."""
    return datetime(2028, mois, jour, heure, minute, tzinfo=TUNIS)


# ---------------------------------------------------------
# PRÉPARATION DES DONNÉES ET DE L'API
# ---------------------------------------------------------

@pytest.fixture
def donnees(repository):
    """
    Given : INV-0456 existe sans historique et INV-0123
    possède une résolution le 2 mars 2028.

    Les demandeurs de test sont fournis par la fixture commune
    repository de Student 4.
    """
    repository.ajouter_equipement("INV-0456")
    repository.ajouter_resolution("INV-0123", le(3, 2))
    return repository


def service_a(repository, instant):
    """Crée un Service avec une horloge fixe."""
    return TicketService(
        repository,
        lambda: instant,
        STATUT_DE_TEST,
    )


def poster(client, repository, demandeur, instant, corps):
    """
    When : envoie une requête HTTP en injectant l'identité du demandeur
    et un Service utilisant une horloge fixe.

    L'identité est injectée en interne : elle ne fait pas partie
    du JSON public de DemandeTicket (QO-04).
    """
    client.app.dependency_overrides[get_demandeur_id] = lambda: demandeur
    client.app.dependency_overrides[get_ticket_service] = (
        lambda: service_a(repository, instant)
    )

    return client.post("/tickets", json=corps)


def ticket_retourne(reponse):
    """Vérifie le succès HTTP et retourne le Ticket JSON."""
    assert reponse.status_code == 201
    return reponse.json()


def date_ticket(ticket, champ):
    """Convertit une date ISO retournée par l'API en datetime."""
    return datetime.fromisoformat(ticket[champ])


# =========================================================
# CRITÈRE 1 — Création immédiate et priorité urgente
# Référence : exemple 1 — RM-01, RM-02, RM-03, RM-11
# =========================================================

def test_critere_01_creation_ticket_urgent(client, donnees):
    # Given : un employé A du personnel universitaire.
    # When : il ouvre un ticket avec tout un service bloqué.
    reponse = poster(
        client,
        donnees,
        "EMP-A",
        le(3, 6),
        {"impact": SERVICE},
    )

    # Then : le ticket est créé avec un numéro et la priorité urgente.
    ticket = ticket_retourne(reponse)

    assert ticket["numero"]
    assert ticket["impact"] == SERVICE
    assert ticket["priorite"] == "urgente"
    assert ticket["numeroInventaire"] is None
    assert ticket["dateResolution"] is None


# =========================================================
# CRITÈRE 2 — Enregistrement du numéro d'inventaire
# Référence : exemple 2 — RM-03, RM-11
# =========================================================

def test_critere_02_equipement_et_priorite_normale(client, donnees):
    # Given : INV-0456 existe sans ticket antérieur.
    # When : l'employé A ouvre un ticket pour un seul poste bloqué.
    reponse = poster(
        client,
        donnees,
        "EMP-A",
        le(3, 6),
        {
            "impact": POSTE,
            "numeroInventaire": "INV-0456",
        },
    )

    # Then : le numéro d'inventaire est conservé et la priorité est normale.
    ticket = ticket_retourne(reponse)

    assert ticket["numero"]
    assert ticket["impact"] == POSTE
    assert ticket["numeroInventaire"] == "INV-0456"
    assert ticket["priorite"] == "normale"


# =========================================================
# CRITÈRE 3 — Priorité basse pour une gêne ou demande
# Référence : exemple 3 — RM-11
# =========================================================

def test_critere_03_priorite_basse(client, donnees):
    # Given : un employé A du personnel universitaire.
    # When : il ouvre un ticket pour une gêne ou demande, sans équipement.
    reponse = poster(
        client,
        donnees,
        "EMP-A",
        le(3, 6),
        {"impact": GENE},
    )

    # Then : la priorité calculée est basse.
    ticket = ticket_retourne(reponse)

    assert ticket["impact"] == GENE
    assert ticket["priorite"] == "basse"
    assert ticket["numeroInventaire"] is None


# =========================================================
# CRITÈRE 4 — Hausse automatique pour la Scolarité
# Référence : exemple 4 — RM-19
# =========================================================

def test_critere_04_hausse_priorite_scolarite(client, donnees):
    # Given : l'employé S appartient à la Scolarité.
    # When : il ouvre un ticket pour un seul poste bloqué.
    reponse = poster(
        client,
        donnees,
        "EMP-S",
        le(3, 6),
        {"impact": POSTE},
    )

    # Then : normale augmente d'un niveau et devient urgente.
    ticket = ticket_retourne(reponse)

    assert ticket["priorite"] == "urgente"


# =========================================================
# CRITÈRE 5 — La priorité ne dépasse jamais urgente
# Référence : exemple 6 — RM-19, RM-10
# =========================================================

def test_critere_05_plafond_priorite_urgente(client, donnees):
    # Given : l'employé D appartient à la Direction.
    # When : il ouvre un ticket avec tout un service bloqué.
    reponse = poster(
        client,
        donnees,
        "EMP-D",
        le(3, 6),
        {"impact": SERVICE},
    )

    # Then : urgente reste urgente, sans niveau supérieur.
    ticket = ticket_retourne(reponse)

    assert ticket["priorite"] == "urgente"


# =========================================================
# CRITÈRE 6 — Historique de résolution de INV-0123
# Références : exemples 7 et 8 — RM-20
# =========================================================

@pytest.mark.parametrize(
    "ouverture, priorite_attendue",
    [
        (le(3, 31), "normale"),
        (le(4, 1), "basse"),
    ],
    ids=["ouverture-31-mars", "ouverture-1-avril"],
)
def test_critere_06_historique_equipement(
    client,
    donnees,
    ouverture,
    priorite_attendue,
):
    # Given : INV-0123 a été résolu le 2 mars 2028.
    # When : l'employé A ouvre une gêne sur ce même équipement.
    reponse = poster(
        client,
        donnees,
        "EMP-A",
        ouverture,
        {
            "impact": GENE,
            "numeroInventaire": "INV-0123",
        },
    )

    # Then : la hausse RM-20 s'applique le 31 mars, mais plus le 1er avril.
    ticket = ticket_retourne(reponse)

    assert ticket["priorite"] == priorite_attendue
    assert ticket["numeroInventaire"] == "INV-0123"


# =========================================================
# CRITÈRE 7 — Une seule hausse au total
# Référence : exemple 9 — RM-19, RM-20, RM-21
# =========================================================

def test_critere_07_une_seule_hausse(client, donnees):
    # Given : l'employé S est de la Scolarité et INV-0123
    # possède une résolution récente.
    # When : il ouvre une gêne sur INV-0123 le 31 mars.
    reponse = poster(
        client,
        donnees,
        "EMP-S",
        le(3, 31),
        {
            "impact": GENE,
            "numeroInventaire": "INV-0123",
        },
    )

    # Then : une seule hausse est appliquée : basse devient normale,
    # et non urgente.
    ticket = ticket_retourne(reponse)

    assert ticket["priorite"] == "normale"


# =========================================================
# CRITÈRE 8 — Échéance urgente le lundi
# Références : exemples 15 et 16 — RM-14, RM-15, RM-16
# =========================================================

@pytest.mark.parametrize(
    "ouverture, echeance_attendue",
    [
        (le(3, 6, 15), le(3, 7, 10)),
        (le(3, 6, 13), le(3, 6, 17)),
    ],
    ids=["lundi-15h-vers-mardi-10h", "lundi-13h-vers-lundi-17h"],
)
def test_critere_08_echeance_urgente_lundi(
    client,
    donnees,
    ouverture,
    echeance_attendue,
):
    # Given : un employé A ouvre un ticket urgent le lundi.
    # When : il ouvre à l'heure indiquée.
    reponse = poster(
        client,
        donnees,
        "EMP-A",
        ouverture,
        {"impact": SERVICE},
    )

    # Then : l'échéance respecte les heures ouvrées.
    ticket = ticket_retourne(reponse)

    assert ticket["priorite"] == "urgente"
    assert date_ticket(ticket, "dateEcheance") == echeance_attendue


# =========================================================
# CRITÈRE 9 — Échéance urgente pendant le week-end
# Référence : exemple 18 — RM-17
# =========================================================

def test_critere_09_echeance_urgente_weekend(client, donnees):
    # Given : un ticket urgent est ouvert le samedi à 10h.
    # When : l'employé A ouvre le ticket.
    reponse = poster(
        client,
        donnees,
        "EMP-A",
        le(3, 11, 10),
        {"impact": SERVICE},
    )

    # Then : le délai commence le lundi à 8h et expire à 12h.
    ticket = ticket_retourne(reponse)

    assert ticket["priorite"] == "urgente"
    assert date_ticket(ticket, "dateEcheance") == le(3, 13, 12)


# =========================================================
# CRITÈRE 10 — Échéance urgente pendant la pause de midi
# Référence : exemple 19 — RM-17
# =========================================================

def test_critere_10_echeance_urgente_pause(client, donnees):
    # Given : un ticket urgent est ouvert mardi à 12h30.
    # When : l'employé A ouvre le ticket pendant la pause.
    reponse = poster(
        client,
        donnees,
        "EMP-A",
        le(3, 7, 12, 30),
        {"impact": SERVICE},
    )

    # Then : le délai commence à 13h et expire à 17h.
    ticket = ticket_retourne(reponse)

    assert ticket["priorite"] == "urgente"
    assert date_ticket(ticket, "dateEcheance") == le(3, 7, 17)


# =========================================================
# CRITÈRE 11 — Échéances normale et basse
# Références : exemples 22 et 23 — RM-14, RM-15
# =========================================================

@pytest.mark.parametrize(
    "impact, ouverture, priorite_attendue, echeance_attendue",
    [
        (
            POSTE,
            le(3, 8, 10),
            "normale",
            le(3, 10, 10),
        ),
        (
            GENE,
            le(3, 9, 14),
            "basse",
            le(3, 16, 14),
        ),
    ],
    ids=["normale-16-heures-ouvrées", "basse-40-heures-ouvrées"],
)
def test_critere_11_echeances_normale_et_basse(
    client,
    donnees,
    impact,
    ouverture,
    priorite_attendue,
    echeance_attendue,
):
    # Given : un employé A ouvre un ticket normal ou bas.
    # When : le ticket est ouvert à la date indiquée.
    reponse = poster(
        client,
        donnees,
        "EMP-A",
        ouverture,
        {"impact": impact},
    )

    # Then : priorité et échéance correspondent au délai ouvré prévu.
    ticket = ticket_retourne(reponse)

    assert ticket["priorite"] == priorite_attendue
    assert date_ticket(ticket, "dateEcheance") == echeance_attendue


# =========================================================
# CRITÈRE 12 — Scolarité : priorité normale et échéance
# Référence : exemple 24 — RM-19, RM-14
# =========================================================

def test_critere_12_scolarite_echeance(client, donnees):
    # Given : l'employé S appartient à la Scolarité.
    # When : il ouvre une gêne lundi à 8h.
    reponse = poster(
        client,
        donnees,
        "EMP-S",
        le(3, 6, 8),
        {"impact": GENE},
    )

    # Then : basse augmente à normale et le délai est de 16h ouvrées.
    ticket = ticket_retourne(reponse)

    assert ticket["priorite"] == "normale"
    assert date_ticket(ticket, "dateEcheance") == le(3, 7, 17)


# =========================================================
# CRITÈRE 13 — Refus d'ouverture par un étudiant
# Référence : exemple 11 — RM-04
# =========================================================

def test_critere_13_refus_etudiant(client, donnees):
    # Given : STUDENT-1 n'appartient pas au personnel universitaire.
    # When : il tente d'ouvrir un ticket.
    reponse = poster(
        client,
        donnees,
        "STUDENT-1",
        le(3, 6),
        {"impact": POSTE},
    )

    # Then : l'API refuse la demande avec HTTP 400 et le schéma Erreur.
    assert reponse.status_code == 400
    assert "message" in reponse.json()
    assert "étudiants" in reponse.json()["message"]
