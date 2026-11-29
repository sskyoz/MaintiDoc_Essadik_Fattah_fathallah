"""Lecture de inventaire.csv et résolution des chemins corpus."""

from __future__ import annotations

import csv
from pathlib import Path

from maintidoc.agent import racine_depot


def chemin_inventaire(corpus: Path | None = None) -> Path:
    if corpus is not None:
        candidat = Path(corpus) / "inventaire.csv"
        if candidat.is_file():
            return candidat
    return racine_depot() / "corpus" / "inventaire.csv"


def charger_inventaire(corpus: Path | None = None) -> list[dict[str, str]]:
    chemin = chemin_inventaire(corpus)
    with chemin.open(encoding="utf-8-sig", newline="") as fichier:
        return list(csv.DictReader(fichier))


def fiche(document_id: str, corpus: Path | None = None) -> dict[str, str]:
    for ligne in charger_inventaire(corpus):
        if ligne["document_id"] == document_id:
            return ligne
    raise LookupError(f"Document inconnu dans l'inventaire : {document_id}")


def groupes_acces(fiche_doc: dict[str, str]) -> list[str]:
    return [g.strip() for g in fiche_doc.get("groupe_acces", "").split(";") if g.strip()]


def chemin_fichier(fiche_doc: dict[str, str], corpus: Path | None = None) -> Path:
    racine = Path(corpus) if corpus is not None else racine_depot() / "corpus"
    # inventaire : fichier relatif à corpus/ (ex. raw/POMPE-A-01/...)
    relatif = fiche_doc["fichier"]
    chemin = racine / relatif
    if not chemin.is_file():
        # si --corpus pointe déjà sur corpus/, éviter corpus/corpus/
        alt = racine_depot() / "corpus" / relatif
        if alt.is_file():
            return alt
        raise FileNotFoundError(f"Fichier introuvable : {chemin}")
    return chemin


def dossier_processed(document_id: str) -> Path:
    return racine_depot() / "data" / "processed" / document_id
