"""Encodeurs texte (BGE-M3) et image (OpenCLIP)."""

from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path

# Modèles figés pour le README / reproductibilité
TEXTE_MODELE = os.environ.get("MAINTIDOC_TEXTE_MODELE", "BAAI/bge-m3")
CLIP_MODELE = os.environ.get("MAINTIDOC_CLIP_MODELE", "ViT-B-32")
CLIP_PRETRAINED = os.environ.get(
    "MAINTIDOC_CLIP_PRETRAINED", "laion2b_s34b_b79k"
)


@lru_cache(maxsize=2)
def _modele_texte(nom: str = TEXTE_MODELE):
    from sentence_transformers import SentenceTransformer

    device = os.environ.get("MAINTIDOC_DEVICE", "cpu")
    return SentenceTransformer(nom, device=device)


def encoder_textes(textes: list[str], *, modele: str | None = None) -> list[list[float]]:
    if not textes:
        return []
    m = _modele_texte(modele or TEXTE_MODELE)
    vecteurs = m.encode(
        textes,
        normalize_embeddings=True,
        show_progress_bar=False,
        batch_size=int(os.environ.get("MAINTIDOC_TEXTE_BATCH", "8")),
    )
    return [v.tolist() for v in vecteurs]


@lru_cache(maxsize=2)
def _modele_clip(modele: str = CLIP_MODELE, pretrained: str = CLIP_PRETRAINED):
    from maintidoc.clip_smoke import charger_clip

    from maintidoc.clip_smoke import MODEL_NAME, PRETRAINED

    if modele == MODEL_NAME and pretrained == PRETRAINED:
        return charger_clip()
    import open_clip
    import torch

    device = "cuda" if torch.cuda.is_available() else "cpu"
    model, _, preprocess = open_clip.create_model_and_transforms(
        modele, pretrained=pretrained
    )
    tokenizer = open_clip.get_tokenizer(modele)
    model = model.to(device).eval()
    return model, preprocess, tokenizer, device


def encoder_images(
    chemins: list[str | Path],
    *,
    modele: str | None = None,
    pretrained: str | None = None,
) -> list[list[float]]:
    import torch
    from PIL import Image

    if not chemins:
        return []
    model, preprocess, _tokenizer, device = _modele_clip(
        modele or CLIP_MODELE, pretrained or CLIP_PRETRAINED
    )
    tenseurs = []
    for chemin in chemins:
        with Image.open(chemin) as image:
            tenseurs.append(preprocess(image.convert("RGB")))
    batch = torch.stack(tenseurs).to(device)
    with torch.inference_mode():
        vecteurs = model.encode_image(batch).float()
        vecteurs = vecteurs / vecteurs.norm(dim=-1, keepdim=True).clamp_min(1e-12)
    return vecteurs.cpu().tolist()


def encoder_texte_clip(
    textes: list[str],
    *,
    modele: str | None = None,
    pretrained: str | None = None,
) -> list[list[float]]:
    """Encode une requête texte dans l'espace CLIP (recherche visuelle)."""
    import torch

    if not textes:
        return []
    model, _preprocess, tokenizer, device = _modele_clip(
        modele or CLIP_MODELE, pretrained or CLIP_PRETRAINED
    )
    tokens = tokenizer(textes).to(device)
    with torch.inference_mode():
        vecteurs = model.encode_text(tokens).float()
        vecteurs = vecteurs / vecteurs.norm(dim=-1, keepdim=True).clamp_min(1e-12)
    return vecteurs.cpu().tolist()
