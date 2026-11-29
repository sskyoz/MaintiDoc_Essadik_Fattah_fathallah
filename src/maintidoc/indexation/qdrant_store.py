"""Collections Qdrant L2 (texte BGE-M3 + images CLIP) avec métadonnées ACL."""

from __future__ import annotations

import os
import uuid
from pathlib import Path
from typing import Any

from maintidoc.agent import racine_depot

COLLECTION_TEXTE = "maintidoc_texte"
COLLECTION_IMAGE = "maintidoc_images"


def dossier_qdrant() -> Path:
    env = os.environ.get("MAINTIDOC_QDRANT_DIR")
    if env:
        return Path(env)
    return racine_depot() / "data" / "qdrant_l2"


def ouvrir_client(chemin: Path | str | None = None):
    from qdrant_client import QdrantClient

    if chemin == ":memory:":
        return QdrantClient(":memory:")
    url = os.environ.get("MAINTIDOC_QDRANT_URL")
    if chemin is None and url:
        return QdrantClient(url=url)
    racine = Path(chemin) if chemin else dossier_qdrant()
    racine.mkdir(parents=True, exist_ok=True)
    return QdrantClient(path=str(racine))


def _point_id(element_id: str) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_URL, element_id))


def assurer_collection(client, nom: str, dimension: int) -> None:
    from qdrant_client.models import Distance, VectorParams

    existantes = {c.name for c in client.get_collections().collections}
    if nom in existantes:
        info = client.get_collection(nom)
        taille = info.config.params.vectors.size
        if taille != dimension:
            raise ValueError(
                f"Collection {nom} dim={taille}, embeddings dim={dimension}"
            )
        return
    client.create_collection(
        collection_name=nom,
        vectors_config=VectorParams(size=dimension, distance=Distance.COSINE),
    )


def upsert_elements(
    client,
    *,
    collection: str,
    elements: list[dict[str, Any]],
    vecteurs: list[list[float]],
) -> int:
    from qdrant_client.models import PointStruct

    if not elements:
        return 0
    assurer_collection(client, collection, len(vecteurs[0]))
    points = []
    for element, vecteur in zip(elements, vecteurs, strict=True):
        payload = {
            "document_id": element["document_id"],
            "version": element.get("version", ""),
            "page": int(element["page"]),
            "element_id": element["element_id"],
            "type_element": element["type_element"],
            "equipement_id": element.get("equipement_id", ""),
            "famille": element.get("famille", ""),
            "groupes_acces": list(element.get("groupes_acces") or []),
            "texte": element.get("texte") or "",
            "chemin_image": element.get("chemin_image"),
            "source": element.get("source") or "",
            "modalite": "image"
            if element["type_element"] in {"figure", "photo"}
            and element.get("chemin_image")
            else "texte",
        }
        cle = f"{collection}:{element['document_id']}:{element['element_id']}"
        points.append(
            PointStruct(id=_point_id(cle), vector=list(vecteur), payload=payload)
        )
    taille = 64
    for debut in range(0, len(points), taille):
        client.upsert(collection_name=collection, points=points[debut : debut + taille])
    return len(points)


def supprimer_document(client, collection: str, document_id: str) -> None:
    from qdrant_client.models import FieldCondition, Filter, FilterSelector, MatchValue

    existantes = {c.name for c in client.get_collections().collections}
    if collection not in existantes:
        return
    if client.count(collection_name=collection).count == 0:
        return
    client.delete(
        collection_name=collection,
        points_selector=FilterSelector(
            filter=Filter(
                must=[
                    FieldCondition(
                        key="document_id", match=MatchValue(value=document_id)
                    )
                ]
            )
        ),
    )


def filtre_groupes(groupes: list[str] | None):
    """Filtre Qdrant : au moins un groupe de l'utilisateur dans groupes_acces."""
    from qdrant_client.models import FieldCondition, Filter, MatchAny

    if not groupes:
        return None
    return Filter(
        must=[FieldCondition(key="groupes_acces", match=MatchAny(any=list(groupes)))]
    )


def rechercher_vecteur(
    client,
    *,
    collection: str,
    vecteur: list[float],
    k: int = 5,
    groupes: list[str] | None = None,
    types: list[str] | None = None,
) -> list[dict[str, Any]]:
    from qdrant_client.models import FieldCondition, Filter, MatchAny

    existantes = {c.name for c in client.get_collections().collections}
    if collection not in existantes:
        return []
    total = int(client.count(collection_name=collection).count)
    if total == 0:
        return []

    must = []
    fg = filtre_groupes(groupes)
    if fg is not None:
        must.extend(fg.must or [])
    if types:
        must.append(FieldCondition(key="type_element", match=MatchAny(any=types)))
    query_filter = Filter(must=must) if must else None

    hits = client.query_points(
        collection_name=collection,
        query=vecteur,
        query_filter=query_filter,
        limit=min(k, total),
        with_payload=True,
    ).points
    lignes = []
    for rang, hit in enumerate(hits, start=1):
        payload = dict(hit.payload or {})
        lignes.append(
            {
                "rang": rang,
                "score": float(hit.score),
                "collection": collection,
                **payload,
            }
        )
    return lignes
