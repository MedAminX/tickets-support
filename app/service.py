"""Service métier US-01 : priorité, échéance et ouverture du ticket."""

from collections.abc import Callable
from datetime import datetime, time, timedelta

from app.depot import TicketRepository
from app.modeles import DemandeTicket, Ticket


class ErreurMetier(Exception):
    """Refus métier documenté et transformable en HTTP 400."""


class DemandeurNonAutorise(ErreurMetier):
    """La personne n'appartient pas au personnel de l'université."""


class ImpactInvalide(ErreurMetier):
    """L'impact fourni n'appartient pas aux choix documentés."""


class TicketService:
    _NIVEAUX = ("basse", "normale", "urgente")
    _DELAIS_HEURES = {"urgente": 4, "normale": 16, "basse": 40}
    _IMPACTS = {
        "Tout un service bloqué": "urgente",
        "Un seul poste bloqué": "normale",
        "Gêne ou demande": "basse",
    }

    def __init__(
        self,
        repository: TicketRepository,
        clock: Callable[[], datetime],
        statut_initial: str,
    ) -> None:
        if not statut_initial or not statut_initial.strip():
            raise ValueError("statut_initial doit être fourni par configuration (QO-07).")
        self.repository = repository
        self.clock = clock
        self.statut_initial = statut_initial

    def determiner_priorite_de_base(self, impact: str) -> str:
        try:
            return self._IMPACTS[impact]
        except (KeyError, TypeError):
            raise ImpactInvalide("L'impact fourni n'est pas reconnu.") from None

    @classmethod
    def _hausser_priorite(cls, priorite: str) -> str:
        index = cls._NIVEAUX.index(priorite)
        return cls._NIVEAUX[min(index + 1, len(cls._NIVEAUX) - 1)]

    @staticmethod
    def _est_service_prioritaire(service: str) -> bool:
        return service.strip().casefold() in {"scolarité", "direction"}

    @staticmethod
    def _resolution_recente(
        derniere_resolution: datetime | None, date_ouverture: datetime
    ) -> bool:
        if derniere_resolution is None or derniere_resolution >= date_ouverture:
            return False
        # Lecture calendaire explicitée par R10 : 02/03 -> hausse jusqu'au 31/03.
        return (date_ouverture.date() - derniere_resolution.date()).days < 30

    def calculer_echeance(
        self, date_ouverture: datetime, priorite: str
    ) -> datetime:
        if priorite not in self._DELAIS_HEURES:
            raise ValueError(f"Priorité inconnue : {priorite}")

        restant = self._DELAIS_HEURES[priorite] * 60
        courant = date_ouverture

        while True:
            debut_matin = datetime.combine(courant.date(), time(8, 0), tzinfo=courant.tzinfo)
            fin_matin = datetime.combine(courant.date(), time(12, 0), tzinfo=courant.tzinfo)
            debut_apres_midi = datetime.combine(courant.date(), time(13, 0), tzinfo=courant.tzinfo)
            fin_journee = datetime.combine(courant.date(), time(17, 0), tzinfo=courant.tzinfo)

            if courant.weekday() >= 5:
                courant = debut_matin + timedelta(days=(7 - courant.weekday()))
                continue
            if courant < debut_matin:
                courant = debut_matin
            elif fin_matin <= courant < debut_apres_midi:
                courant = debut_apres_midi
            elif courant >= fin_journee:
                courant = debut_matin + timedelta(days=1)
                continue

            # Période ouvrée courante : matin ou après-midi.
            limite = fin_matin if courant < fin_matin else fin_journee
            disponibles = int((limite - courant).total_seconds() // 60)
            if restant <= disponibles:
                return courant + timedelta(minutes=restant)
            restant -= disponibles

            if limite == fin_matin:
                courant = debut_apres_midi
            else:
                prochain_jour = courant.date() + timedelta(days=1)
                courant = datetime.combine(prochain_jour, time(8, 0), tzinfo=courant.tzinfo)

    def ouvrir_ticket(self, demande: DemandeTicket, demandeur_id: str) -> Ticket:
        # 1. Vérifier l'éligibilité auprès du Repository.
        demandeur = self.repository.verifier_eligibilite_demande(demandeur_id)
        if not demandeur.est_personnel:
            raise DemandeurNonAutorise(
                "Les étudiants ne peuvent pas ouvrir directement un ticket."
            )

        # NQ-01 : le schéma accepte l'absence d'impact, mais le client n'a pas
        # défini le comportement métier. Ne pas inventer de priorité.
        if demande.impact is None:
            raise NotImplementedError("NQ-01 à confirmer : impact absent.")

        # 2. Priorité de base selon RM-11.
        priorite = self.determiner_priorite_de_base(demande.impact)

        # 3. Évaluer les deux conditions de hausse ; RM-21 limite à une hausse.
        hausse_requise = self._est_service_prioritaire(demandeur.service)
        date_ouverture = self.clock()
        if demande.numeroInventaire:
            derniere_resolution = self.repository.obtenir_derniere_resolution(
                demande.numeroInventaire
            )
            hausse_requise = hausse_requise or self._resolution_recente(
                derniere_resolution, date_ouverture
            )
        if hausse_requise:
            priorite = self._hausser_priorite(priorite)

        # 4. Calculer l'échéance selon la priorité finale (RM-14 à RM-17).
        echeance = self.calculer_echeance(date_ouverture, priorite)

        # 5. Construire et enregistrer immédiatement le ticket.
        ticket = Ticket(
            numero="",
            impact=demande.impact,
            priorite=priorite,
            dateOuverture=date_ouverture,
            dateEcheance=echeance,
            dateResolution=None,
            statut=self.statut_initial,
            numeroInventaire=demande.numeroInventaire,
        )
        return self.repository.enregistrer_ticket(ticket)
