"""Reciprocal Rank Fusion."""

from __future__ import annotations

from typing import Any


def _cle(hit: dict[str, Any]) -> tuple:
    return (
        str(hit.get("document_id")),
        int(hit.get("page") or 0),
        str(hit.get("element_id")),
    )


def fusion_rrf(
    listes: list[list[dict[str, Any]]],
    *,
    k: int = 60,
    top_n: int = 5,
) -> list[dict[str, Any]]:
    """Fusionne plusieurs listes classées (RRF)."""
    scores: dict[tuple, float] = {}
    exemplaires: dict[tuple, dict[str, Any]] = {}
    for liste in listes:
        for rang, hit in enumerate(liste, start=1):
            cle = _cle(hit)
            scores[cle] = scores.get(cle, 0.0) + 1.0 / (k + rang)
            if cle not in exemplaires:
                exemplaires[cle] = dict(hit)
    ordonnes = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    sorties: list[dict[str, Any]] = []
    for rang, (cle, score) in enumerate(ordonnes[:top_n], start=1):
        item = dict(exemplaires[cle])
        item["rang"] = rang
        item["score_rrf"] = score
        sorties.append(item)
    return sorties
