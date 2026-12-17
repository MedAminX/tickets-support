"""API HTTP US-01. La route ne contient aucune règle métier."""

import os
from collections.abc import Callable
from datetime import datetime

from fastapi import Depends, FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.depot import TicketRepository
from app.modeles import DemandeTicket, Erreur, Ticket
from app.service import ErreurMetier, TicketService


def get_ticket_service() -> TicketService:
    """Dépendance du Service ; configurée par creer_app ou remplacée en test."""
    raise RuntimeError("TicketService non configuré.")


def get_demandeur_id() -> str:
    """Point d'injection interne ; QO-04 (authentification) reste ouverte."""
    raise RuntimeError(
        "QO-04 non résolue : aucun mécanisme de production ne fournit le demandeur."
    )


def creer_app(
    repository: TicketRepository | None = None,
    clock: Callable[[], datetime] | None = None,
    statut_initial: str | None = None,
) -> FastAPI:
    depot = repository or TicketRepository(os.getenv("TICKETS_DB_PATH", "tickets.db"))
    horloge = clock or (lambda: datetime.now().astimezone())
    statut_configure = statut_initial if statut_initial is not None else os.getenv("TICKET_STATUT_INITIAL")
    service = (
        TicketService(depot, horloge, statut_configure)
        if statut_configure is not None
        else None
    )

    app = FastAPI(title="Gestion des tickets d'incident", version="1.0.0")
    app.state.ticket_repository = depot
    app.state.ticket_service = service

    def service_configure() -> TicketService:
        if service is None:
            raise RuntimeError("QO-07 non résolue : configurer TICKET_STATUT_INITIAL.")
        return service

    app.dependency_overrides[get_ticket_service] = service_configure

    @app.exception_handler(RequestValidationError)
    async def demande_mal_formee(_requete, erreur: RequestValidationError):
        return JSONResponse(
            status_code=400,
            content=Erreur(message="Demande mal formée : vérifiez les champs transmis.").model_dump(),
        )

    @app.post(
        "/tickets",
        status_code=201,
        response_model=Ticket,
        responses={400: {"model": Erreur, "description": "Demande refusée par une règle métier"}},
        operation_id="ouvrirTicket",
        summary="Ouvrir un ticket et déterminer sa priorité (US-01)",
    )
    def ouvrir_ticket(
        demande: DemandeTicket,
        service: TicketService = Depends(get_ticket_service),
        demandeur_id: str = Depends(get_demandeur_id),
    ):
        try:
            return service.ouvrir_ticket(demande, demandeur_id)
        except ErreurMetier as refus:
            return JSONResponse(status_code=400, content=Erreur(message=str(refus)).model_dump())

    return app


# L'application est importable même tant que QO-04/QO-07 restent ouvertes.
# Pour l'exécuter, l'équipe devra fournir les décisions/configurations requises.
app = creer_app()
