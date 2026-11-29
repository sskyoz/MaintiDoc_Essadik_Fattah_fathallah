"""Indexation des elements.json vers Qdrant (texte + images)."""

from __future__ import annotations

import json
import time
from dataclasses import dataclass
from pathlib import Path

from maintidoc.ingestion.inventaire import charger_inventaire, dossier_processed
from maintidoc.indexation.encodeurs import (
    CLIP_MODELE,
    CLIP_PRETRAINED,
    TEXTE_MODELE,
    encoder_images,
    encoder_textes,
)
from maintidoc.indexation.qdrant_store import (
    COLLECTION_IMAGE,
    COLLECTION_TEXTE,
    ouvrir_client,
    supprimer_document,
    upsert_elements,
)


@dataclass
class ResultatIndexation:
    document_id: str
    texte: int
    images: int
    secondes: float


def _charger_elements(document_id: str) -> list[dict]:
    chemin = dossier_processed(document_id) / "elements.json"
    if not chemin.is_file():
        raise FileNotFoundError(
            f"Pas d'éléments pour {document_id}. Lancez d'abord scripts/ingest.py"
        )
    data = json.loads(chemin.read_text(encoding="utf-8"))
    return list(data.get("elements") or [])


def indexer_document(
    document_id: str,
    *,
    client=None,
    batch_texte: int = 8,
) -> ResultatIndexation:
    debut = time.perf_counter()
    cli = client or ouvrir_client()
    elements = _charger_elements(document_id)

    textes = [
        e
        for e in elements
        if e.get("texte") and e.get("type_element") in {"passage", "tableau", "page"}
    ]
    images = [
        e
        for e in elements
        if e.get("chemin_image") and Path(e["chemin_image"]).is_file()
    ]

    supprimer_document(cli, COLLECTION_TEXTE, document_id)
    supprimer_document(cli, COLLECTION_IMAGE, document_id)

    n_texte = 0
    if textes:
        for debut_lot in range(0, len(textes), batch_texte):
            lot = textes[debut_lot : debut_lot + batch_texte]
            vecteurs = encoder_textes([e["texte"] for e in lot])
            n_texte += upsert_elements(
                cli, collection=COLLECTION_TEXTE, elements=lot, vecteurs=vecteurs
            )

    n_images = 0
    if images:
        for debut_lot in range(0, len(images), 4):
            lot = images[debut_lot : debut_lot + 4]
            vecteurs = encoder_images([e["chemin_image"] for e in lot])
            n_images += upsert_elements(
                cli, collection=COLLECTION_IMAGE, elements=lot, vecteurs=vecteurs
            )

    return ResultatIndexation(
        document_id=document_id,
        texte=n_texte,
        images=n_images,
        secondes=time.perf_counter() - debut,
    )


def indexer_corpus(
    *,
    client=None,
    document_ids: list[str] | None = None,
) -> dict[str, ResultatIndexation]:
    cli = client or ouvrir_client()
    ids = document_ids or [f["document_id"] for f in charger_inventaire()]
    sorties: dict[str, ResultatIndexation] = {}
    print(
        f"[index] modèle texte={TEXTE_MODELE} | "
        f"CLIP={CLIP_MODELE}/{CLIP_PRETRAINED}"
    )
    for doc_id in ids:
        print(f"[index] {doc_id} …")
        try:
            r = indexer_document(doc_id, client=cli)
        except FileNotFoundError as exc:
            print(f"  skip : {exc}")
            continue
        sorties[doc_id] = r
        print(
            f"  → texte={r.texte} images={r.images} en {r.secondes:.1f}s"
        )
    return sorties
