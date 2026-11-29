"""Chargement de config/utilisateurs.yaml."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from maintidoc.agent import racine_depot


def chemin_utilisateurs() -> Path:
    return racine_depot() / "config" / "utilisateurs.yaml"


def charger_utilisateurs(chemin: Path | None = None) -> dict[str, Any]:
    path = chemin or chemin_utilisateurs()
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    return dict(data.get("utilisateurs") or {})


def groupes_utilisateur(user_id: str, chemin: Path | None = None) -> list[str]:
    users = charger_utilisateurs(chemin)
    if user_id not in users:
        raise LookupError(f"Utilisateur inconnu : {user_id}")
    groupes = users[user_id].get("groupes") or []
    return [str(g) for g in groupes]


def document_autorise(
    groupes_doc: list[str],
    groupes_user: list[str],
) -> bool:
    return bool(set(groupes_doc) & set(groupes_user))
