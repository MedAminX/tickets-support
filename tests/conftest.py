"""Fixtures communes US-01 — infrastructure de test (étudiant 4).

Chaque test reçoit une base SQLite en mémoire neuve : aucune donnée ne
circule d'un test à l'autre et aucun fichier de base n'est créé.

Fixtures fournies aux étudiants 2 et 3 (contrat technique v1, §6.3.7) :

- ``repository`` : ``TicketRepository`` isolé, alimenté avec les demandeurs
  de la story (``EMP-A``, ``EMP-S``, ``EMP-D``, ``STUDENT-1``) et les
  équipements ``INV-0123`` (ticket résolu le 2 mars 2028, année des exemples
  des tests) et ``INV-0456`` (sans historique). ``INV-9999`` est volontairement
  absent du registre : l'exemple 13 reste « À confirmer » (NQ-02).
- ``clock`` : horloge déterministe et réglable. Elle retourne par défaut le
  lundi 6 mars 2028 à 09:00 (Africa/Tunis, UTC+1) ; un test peut la déplacer
  avec ``clock.fixer(instant)`` ou ``clock.avancer(**kwargs)``. Les tests
  d'échéance ne dépendent donc jamais de l'horloge réelle.
- ``ticket_service`` : ``TicketService`` branché sur ``repository`` et
  ``clock``.
- ``client`` : ``TestClient`` HTTP sur une application isolée partageant le
  même ``repository`` que le test. Le demandeur par défaut est ``EMP-A`` ;
  un test peut le remplacer via
  ``client.app.dependency_overrides[get_demandeur_id]``.

Limites assumées, à ne pas confondre avec des décisions du client :

- L'identité du demandeur est injectée en interne (``get_demandeur_id``),
  jamais dans le JSON ``DemandeTicket`` : QO-04 (authentification) reste
  ouverte, ce n'est pas un mécanisme de production.
- ``STATUT_DE_TEST`` est une valeur technique : la valeur du statut initial
  n'est pas décidée (QO-07).
- Aucun jour férié n'est modélisé : QO-13 reste ouverte.
"""

import os
from datetime import datetime, timedelta, timezone

# app.main crée une application au niveau module : sans ceci, son import
# créerait un fichier tickets.db dans le dépôt pendant les tests.
# Les fixtures ci-dessous utilisent de toute façon leur propre base mémoire.
os.environ.setdefault("TICKETS_DB_PATH", ":memory:")

import pytest
from fastapi.testclient import TestClient

from app.depot import TicketRepository
from app.main import creer_app, get_demandeur_id, get_ticket_service
from app.modeles import Demandeur
from app.service import TicketService

# Fuseau des exemples de la story (Tunis, UTC+1, sans heure d'été).
TUNIS = timezone(timedelta(hours=1))

# QO-07 ouverte : valeur technique de test, pas une décision métier.
STATUT_DE_TEST = "statut-de-test"

# Instant de référence : lundi 6 mars 2028, 09:00, en heures ouvrées.
INSTANT_DE_REFERENCE = datetime(2028, 3, 6, 9, 0, tzinfo=TUNIS)

# Résolution antérieure de INV-0123 : 2 mars (exemples 7 à 10 et 25),
# dans l'année 2028 retenue par les tests des exemples et des critères.
RESOLUTION_INV_0123 = datetime(2028, 3, 2, 9, 0, tzinfo=TUNIS)

DEMANDEURS_DE_TEST = (
    Demandeur(id="EMP-A", est_personnel=True, service="Service ordinaire"),
    Demandeur(id="EMP-S", est_personnel=True, service="Scolarité"),
    Demandeur(id="EMP-D", est_personnel=True, service="Direction"),
    Demandeur(id="STUDENT-1", est_personnel=False, service="Non éligible"),
)


class HorlogeControlee:
    """Horloge injectable : callable sans argument, réglable par le test."""

    def __init__(self, instant: datetime = INSTANT_DE_REFERENCE) -> None:
        self._instant = instant

    def __call__(self) -> datetime:
        return self._instant

    def fixer(self, instant: datetime) -> None:
        """Fixe l'instant courant retourné par l'horloge."""
        self._instant = instant

    def avancer(self, **kwargs) -> None:
        """Avance l'instant courant (arguments de ``datetime.timedelta``)."""
        self._instant += timedelta(**kwargs)


@pytest.fixture
def repository():
    """Repository SQLite en mémoire, recréé et refermé à chaque test."""
    depot = TicketRepository(":memory:")
    for demandeur in DEMANDEURS_DE_TEST:
        depot.ajouter_demandeur(demandeur)
    depot.ajouter_equipement("INV-0456")  # connu, sans ticket antérieur
    depot.ajouter_resolution("INV-0123", RESOLUTION_INV_0123)
    # INV-9999 reste absent du registre (exemple 13, NQ-02 à confirmer).
    yield depot
    depot.fermer()


@pytest.fixture
def clock():
    """Horloge déterministe, réglable avec ``fixer`` / ``avancer``."""
    return HorlogeControlee()


@pytest.fixture
def ticket_service(repository, clock):
    """Service US-01 sur la base isolée et l'horloge contrôlée du test."""
    return TicketService(repository, clock, STATUT_DE_TEST)


@pytest.fixture
def client(repository, ticket_service):
    """Client HTTP de test partageant la base isolée du test.

    Le Service et le demandeur sont injectés par dépendances internes ;
    les tests peuvent les remplacer via ``client.app.dependency_overrides``.
    """
    app = creer_app(repository=repository, statut_initial=STATUT_DE_TEST)
    app.dependency_overrides[get_ticket_service] = lambda: ticket_service
    app.dependency_overrides[get_demandeur_id] = lambda: "EMP-A"
    with TestClient(app) as client_http:
        yield client_http
    app.dependency_overrides.clear()
