"""US-01 — Ouvrir un ticket : un test par exemple de la story.

test_regle vérifie la décision du Service (sans HTTP) ; test_contrat vérifie
ce que reçoit le client de l'API (code HTTP et corps de la réponse).
Les exemples 12 à 14 sont « À confirmer » : ils sont ignorés avec leur raison.

Année des exemples : 2028, car l'exemple 25 demande un 31 mars qui soit un
vendredi (le 2 mars 2028 est un jeudi). Aucun jour férié n'est pris en compte.
"""

from datetime import datetime, timedelta, timezone

import pytest

from app.main import get_demandeur_id, get_ticket_service
from app.modeles import DemandeTicket
from app.service import DemandeurNonAutorise, TicketService

TUNIS = timezone(timedelta(hours=1))
STATUT_DE_TEST = "statut-de-test"  # QO-07 ouverte : valeur technique seulement

SERVICE, POSTE, GENE = "Tout un service bloqué", "Un seul poste bloqué", "Gêne ou demande"


def le(mois, jour, heure=9, minute=0):
    return datetime(2028, mois, jour, heure, minute, tzinfo=TUNIS)


# Semaine du lundi 6 mars 2028 (6 = lundi ... 11 = samedi, 13 = lundi suivant).
EXEMPLES = [
    # n°, demandeur, impact, équipement, ouverture, priorité, échéance
    (1, "EMP-A", SERVICE, None, le(3, 6), "urgente", le(3, 6, 14)),
    (2, "EMP-A", POSTE, "INV-0456", le(3, 6), "normale", le(3, 8)),
    (3, "EMP-A", GENE, None, le(3, 6), "basse", le(3, 13)),
    (4, "EMP-S", POSTE, None, le(3, 6), "urgente", le(3, 6, 14)),
    (5, "EMP-S", GENE, None, le(3, 6), "normale", le(3, 8)),
    (6, "EMP-D", SERVICE, None, le(3, 6), "urgente", le(3, 6, 14)),
    (7, "EMP-A", GENE, "INV-0123", le(3, 31), "normale", le(4, 4)),
    (8, "EMP-A", GENE, "INV-0123", le(4, 1), "basse", le(4, 7, 17)),
    (9, "EMP-S", GENE, "INV-0123", le(3, 31), "normale", le(4, 4)),
    (10, "EMP-A", SERVICE, "INV-0123", le(3, 31), "urgente", le(3, 31, 14)),
    (15, "EMP-A", SERVICE, None, le(3, 6, 15), "urgente", le(3, 7, 10)),
    (16, "EMP-A", SERVICE, None, le(3, 6, 13), "urgente", le(3, 6, 17)),
    (17, "EMP-A", SERVICE, None, le(3, 10, 16), "urgente", le(3, 13, 11)),
    (18, "EMP-A", SERVICE, None, le(3, 11, 10), "urgente", le(3, 13, 12)),
    (19, "EMP-A", SERVICE, None, le(3, 7, 12, 30), "urgente", le(3, 7, 17)),
    (20, "EMP-A", SERVICE, None, le(3, 6, 19), "urgente", le(3, 7, 12)),
    (21, "EMP-A", POSTE, None, le(3, 6, 8), "normale", le(3, 7, 17)),
    (22, "EMP-A", POSTE, None, le(3, 8, 10), "normale", le(3, 10, 10)),
    (23, "EMP-A", GENE, None, le(3, 9, 14), "basse", le(3, 16, 14)),
    (24, "EMP-S", GENE, None, le(3, 6, 8), "normale", le(3, 7, 17)),
    (25, "EMP-A", POSTE, "INV-0123", le(3, 31, 8), "urgente", le(3, 31, 12)),
]
IDS = [f"exemple {e[0]}" for e in EXEMPLES]


@pytest.fixture
def donnees(repository):
    """Ajoute la résolution du 2 mars de l'année des exemples."""
    repository.ajouter_equipement("INV-0456")
    repository.ajouter_resolution("INV-0123", le(3, 2))
    return repository


def service_a(repository, instant):
    """Service dont l'horloge est figée à l'instant de l'exemple."""
    return TicketService(repository, lambda: instant, STATUT_DE_TEST)


def poster(client, repository, demandeur, instant, corps):
    client.app.dependency_overrides[get_demandeur_id] = lambda: demandeur
    client.app.dependency_overrides[get_ticket_service] = lambda: service_a(repository, instant)
    return client.post("/tickets", json=corps)


@pytest.mark.parametrize(
    "numero, demandeur, impact, equipement, ouverture, priorite, echeance",
    EXEMPLES, ids=IDS,
)
def test_regle(donnees, numero, demandeur, impact, equipement, ouverture, priorite, echeance):
    demande = DemandeTicket(impact=impact, numeroInventaire=equipement)

    ticket = service_a(donnees, ouverture).ouvrir_ticket(demande, demandeur)

    assert ticket.numero
    assert ticket.impact == impact
    assert ticket.numeroInventaire == equipement
    assert ticket.dateOuverture == ouverture
    assert ticket.priorite == priorite
    assert ticket.dateEcheance == echeance
    assert ticket.dateResolution is None


@pytest.mark.parametrize(
    "numero, demandeur, impact, equipement, ouverture, priorite, echeance",
    EXEMPLES, ids=IDS,
)
def test_contrat(client, donnees, numero, demandeur, impact, equipement, ouverture, priorite, echeance):
    corps = {"impact": impact}
    if equipement:
        corps["numeroInventaire"] = equipement

    reponse = poster(client, donnees, demandeur, ouverture, corps)

    assert reponse.status_code == 201
    ticket = reponse.json()
    assert ticket["numero"]
    assert ticket["impact"] == impact
    assert ticket["numeroInventaire"] == equipement
    assert ticket["priorite"] == priorite
    assert datetime.fromisoformat(ticket["dateEcheance"]) == echeance
    assert ticket["dateResolution"] is None


# Exemple 11 : un étudiant est refusé (RM-04).
def test_regle_exemple_11(donnees):
    with pytest.raises(DemandeurNonAutorise, match="étudiants"):
        service_a(donnees, le(3, 6)).ouvrir_ticket(DemandeTicket(impact=POSTE), "STUDENT-1")


def test_contrat_exemple_11(client, donnees):
    reponse = poster(client, donnees, "STUDENT-1", le(3, 6), {"impact": POSTE})

    assert reponse.status_code == 400
    assert "étudiants" in reponse.json()["message"]


@pytest.mark.skip(reason="Exemple 12 à confirmer (NQ-01) : aucun impact choisi")
def test_exemple_12():
    pass


@pytest.mark.skip(reason="Exemple 13 à confirmer (NQ-02) : équipement INV-9999 absent du registre")
def test_exemple_13():
    pass


@pytest.mark.skip(reason="Exemple 14 à confirmer (QO-06) : ticket ouvert par un technicien")
def test_exemple_14():
    pass
