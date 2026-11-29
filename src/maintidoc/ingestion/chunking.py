"""Découpage en passages, tableaux et figures recherchables."""

from __future__ import annotations

import re
from typing import Any, Iterator

# ~500 caractères ≈ fenêtre confortable pour BGE-M3 et lecture humaine ;
# chevauchement 80 caractères pour ne pas couper un code d'alarme en deux.
TAILLE_PASSAGE = 500
CHEVAUCHEMENT = 80


def decouper_passages(
    texte: str,
    *,
    taille: int = TAILLE_PASSAGE,
    chevauchement: int = CHEVAUCHEMENT,
) -> Iterator[str]:
    """Découpe par fenêtres caractères, en priorisant les fins de paragraphe."""
    if not 0 <= chevauchement < taille:
        raise ValueError("chevauchement doit être < taille")
    nettoye = re.sub(r"[ \t]+", " ", texte).strip()
    if not nettoye:
        return
    debut = 0
    n = len(nettoye)
    while debut < n:
        fin = min(n, debut + taille)
        if fin < n:
            fenetre = nettoye[debut:fin]
            pivot = max(fenetre.rfind("\n"), fenetre.rfind(". "), fenetre.rfind("; "))
            if pivot >= taille // 3:
                fin = debut + pivot + 1
        fragment = nettoye[debut:fin].strip()
        if fragment:
            yield fragment
        if fin >= n:
            break
        debut = max(debut + 1, fin - chevauchement)


def element_base(
    *,
    document_id: str,
    version: str,
    page: int,
    element_id: str,
    type_element: str,
    equipement_id: str,
    famille: str,
    groupes: list[str],
    texte: str = "",
    chemin_image: str | None = None,
    source: str = "",
) -> dict[str, Any]:
    return {
        "document_id": document_id,
        "version": version,
        "page": page,
        "element_id": element_id,
        "type_element": type_element,
        "equipement_id": equipement_id,
        "famille": famille,
        "groupes_acces": groupes,
        "texte": texte,
        "chemin_image": chemin_image,
        "source": source,
    }
