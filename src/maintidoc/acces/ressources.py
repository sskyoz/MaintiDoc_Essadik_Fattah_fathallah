"""Contrôle d'ouverture de pages / images (après identification du document)."""

from __future__ import annotations

from maintidoc.acces.utilisateurs import document_autorise, groupes_utilisateur
from maintidoc.ingestion.inventaire import fiche, groupes_acces


def acces_document(document_id: str, utilisateur: str) -> bool:
    """Refuse l'ouverture si l'utilisateur n'a aucun groupe en commun."""
    groupes_user = groupes_utilisateur(utilisateur)
    groupes_doc = groupes_acces(fiche(document_id))
    return document_autorise(groupes_doc, groupes_user)


def exiger_acces(document_id: str, utilisateur: str) -> None:
    if not acces_document(document_id, utilisateur):
        raise PermissionError(
            f"Accès refusé à {document_id} pour l'utilisateur {utilisateur}"
        )
