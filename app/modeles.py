"""Modèles métier et schémas HTTP de US-01.

Les noms et champs publics suivent docs/api/openapi.yaml et le Contrat
technique v1. Les informations d'identité ne font pas partie du JSON public.
"""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict


Priorite = Literal["urgente", "normale", "basse"]


class DemandeTicket(BaseModel):
    """Corps de POST /tickets ; impact reste optionnel selon OpenAPI."""

    model_config = ConfigDict(extra="forbid")

    impact: str | None = None
    numeroInventaire: str | None = None


class Demandeur(BaseModel):
    id: str
    est_personnel: bool
    service: str


class Ticket(BaseModel):
    numero: str
    impact: str
    priorite: Priorite
    dateOuverture: datetime
    dateEcheance: datetime
    dateResolution: datetime | None
    statut: str
    numeroInventaire: str | None = None


class Erreur(BaseModel):
    message: str
