"""Service de recherche multimodale avec ACL avant requête Qdrant."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Literal

from maintidoc.acces.utilisateurs import groupes_utilisateur
from maintidoc.indexation.encodeurs import (
    encoder_images,
    encoder_texte_clip,
    encoder_textes,
)
from maintidoc.indexation.qdrant_store import (
    COLLECTION_IMAGE,
    COLLECTION_TEXTE,
    ouvrir_client,
    rechercher_vecteur,
)
from maintidoc.recherche.rrf import fusion_rrf

ModeRecherche = Literal["texte", "multimodal"]


def rechercher(
    question: str,
    *,
    utilisateur: str,
    photo: str | Path | None = None,
    mode: ModeRecherche = "multimodal",
    k: int = 5,
    client=None,
) -> list[dict[str, Any]]:
    """Recherche top-k sourcée ; filtrage groupes AVANT les requêtes Qdrant."""
    groupes = groupes_utilisateur(utilisateur)
    cli = client or ouvrir_client()
    listes: list[list[dict[str, Any]]] = []

    if question.strip():
        vecteur_texte = encoder_textes([question])[0]
        listes.append(
            rechercher_vecteur(
                cli,
                collection=COLLECTION_TEXTE,
                vecteur=vecteur_texte,
                k=max(k * 3, 15),
                groupes=groupes,
            )
        )
        if mode == "multimodal":
            vecteur_clip = encoder_texte_clip([question])[0]
            listes.append(
                rechercher_vecteur(
                    cli,
                    collection=COLLECTION_IMAGE,
                    vecteur=vecteur_clip,
                    k=max(k * 3, 15),
                    groupes=groupes,
                )
            )

    if photo is not None:
        vecteur_photo = encoder_images([photo])[0]
        listes.append(
            rechercher_vecteur(
                cli,
                collection=COLLECTION_IMAGE,
                vecteur=vecteur_photo,
                k=max(k * 3, 15),
                groupes=groupes,
            )
        )

    if not listes:
        return []
    return fusion_rrf(listes, top_n=k)
