"""Repository SQLite pour les données nécessaires à US-01.

Les méthodes ajouter_demandeur/ajouter_equipement/ajouter_resolution servent
à alimenter les données importées et les fixtures. Elles ne sont pas des
opérations de l'API publique.
"""

import sqlite3
from datetime import datetime
from pathlib import Path

from app.modeles import Demandeur, Ticket


class TicketRepository:
    def __init__(self, fichier: str | Path = ":memory:") -> None:
        self.base = sqlite3.connect(str(fichier), check_same_thread=False)
        self.base.row_factory = sqlite3.Row
        self.base.execute("PRAGMA foreign_keys = ON")
        self.base.executescript(
            """
            CREATE TABLE IF NOT EXISTS demandeur (
                id TEXT PRIMARY KEY,
                est_personnel INTEGER NOT NULL,
                service TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS equipement (
                numero_inventaire TEXT PRIMARY KEY
            );
            CREATE TABLE IF NOT EXISTS resolution (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                numero_inventaire TEXT NOT NULL
                    REFERENCES equipement(numero_inventaire),
                date_resolution TEXT NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_resolution_equipement_date
                ON resolution(numero_inventaire, date_resolution DESC);
            CREATE TABLE IF NOT EXISTS ticket (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                impact TEXT NOT NULL,
                priorite TEXT NOT NULL,
                date_ouverture TEXT NOT NULL,
                date_echeance TEXT NOT NULL,
                date_resolution TEXT,
                statut TEXT NOT NULL,
                numero_inventaire TEXT
            );
            """
        )
        self.base.commit()

    def verifier_eligibilite_demande(self, demandeur_id: str) -> Demandeur:
        ligne = self.base.execute(
            "SELECT id, est_personnel, service FROM demandeur WHERE id = ?",
            (demandeur_id,),
        ).fetchone()
        if ligne is None:
            raise LookupError(f"Demandeur inconnu dans l'annuaire : {demandeur_id}")
        return Demandeur(
            id=ligne["id"],
            est_personnel=bool(ligne["est_personnel"]),
            service=ligne["service"],
        )

    def obtenir_derniere_resolution(
        self, numero_inventaire: str
    ) -> datetime | None:
        equipement = self.base.execute(
            "SELECT 1 FROM equipement WHERE numero_inventaire = ?",
            (numero_inventaire,),
        ).fetchone()
        if equipement is None:
            # NQ-02 est ouverte : ne pas assimiler un équipement inconnu à un
            # équipement connu sans historique, ni décider d'un refus métier.
            raise NotImplementedError(
                f"NQ-02 à confirmer : équipement {numero_inventaire!r} absent du registre."
            )

        ligne = self.base.execute(
            """SELECT date_resolution FROM resolution
               WHERE numero_inventaire = ?
               ORDER BY date_resolution DESC, id DESC LIMIT 1""",
            (numero_inventaire,),
        ).fetchone()
        return datetime.fromisoformat(ligne["date_resolution"]) if ligne else None

    def enregistrer_ticket(self, ticket: Ticket) -> Ticket:
        curseur = self.base.execute(
            """INSERT INTO ticket
               (impact, priorite, date_ouverture, date_echeance,
                date_resolution, statut, numero_inventaire)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (
                ticket.impact,
                ticket.priorite,
                ticket.dateOuverture.isoformat(),
                ticket.dateEcheance.isoformat(),
                ticket.dateResolution.isoformat() if ticket.dateResolution else None,
                ticket.statut,
                ticket.numeroInventaire,
            ),
        )
        self.base.commit()
        return ticket.model_copy(update={"numero": str(curseur.lastrowid)})

    # Méthodes de préparation des données importées et des tests.
    def ajouter_demandeur(self, demandeur: Demandeur) -> None:
        self.base.execute(
            "INSERT OR REPLACE INTO demandeur VALUES (?, ?, ?)",
            (demandeur.id, int(demandeur.est_personnel), demandeur.service),
        )
        self.base.commit()

    def ajouter_equipement(self, numero_inventaire: str) -> None:
        self.base.execute(
            "INSERT OR IGNORE INTO equipement(numero_inventaire) VALUES (?)",
            (numero_inventaire,),
        )
        self.base.commit()

    def ajouter_resolution(
        self, numero_inventaire: str, date_resolution: datetime
    ) -> None:
        self.ajouter_equipement(numero_inventaire)
        self.base.execute(
            "INSERT INTO resolution(numero_inventaire, date_resolution) VALUES (?, ?)",
            (numero_inventaire, date_resolution.isoformat()),
        )
        self.base.commit()

    def fermer(self) -> None:
        self.base.close()
