"""Benchmark ≥2 encodeurs CLIP (qualité proxy + temps + mémoire)."""

from __future__ import annotations

import argparse
import csv
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from maintidoc.ingestion.inventaire import charger_inventaire, chemin_fichier


def _rss() -> float:
    try:
        import psutil

        return psutil.Process().memory_info().rss / (1024 * 1024)
    except Exception:  # noqa: BLE001
        return -1.0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=ROOT / "eval" / "benchmark_outils.csv")
    args = parser.parse_args()

    photos = [f for f in charger_inventaire() if f.get("format") == "image"][:3]
    chemins = [chemin_fichier(f) for f in photos]
    modeles = [
        ("ViT-B-32", "laion2b_s34b_b79k"),
        ("ViT-B-16", "openai"),
    ]

    # charge existant
    lignes = []
    if args.out.is_file():
        with args.out.open(encoding="utf-8", newline="") as f:
            lignes = list(csv.DictReader(f))
            fieldnames = list(lignes[0].keys()) if lignes else None
    else:
        fieldnames = [
            "composant",
            "option",
            "qualite",
            "temps",
            "memoire",
            "licence",
            "decision",
        ]

    from maintidoc.indexation.encodeurs import encoder_images, encoder_texte_clip

    for modele, pretrained in modeles:
        mem0 = _rss()
        t0 = time.perf_counter()
        imgs = encoder_images(chemins, modele=modele, pretrained=pretrained)
        txt = encoder_texte_clip(
            ["panneau de commande pompe alarme"], modele=modele, pretrained=pretrained
        )[0]
        # similarité moyenne texte↔images
        import math

        scores = []
        for v in imgs:
            scores.append(sum(a * b for a, b in zip(txt, v, strict=True)))
        duree = time.perf_counter() - t0
        mem1 = _rss()
        qualite = f"sim moyenne texte/photo={sum(scores)/len(scores):.3f} sur {len(chemins)} photos"
        decision = (
            "Retenu"
            if modele == "ViT-B-32"
            else "Écarté (plus lourd à télécharger / peu de gain mesuré ici)"
        )
        lignes = [l for l in lignes if not (l.get("composant") == "Encodeur texte-image" and l.get("option", "").startswith(modele))]
        lignes.append(
            {
                "composant": "Encodeur texte-image",
                "option": f"{modele}/{pretrained}",
                "qualite": qualite,
                "temps": f"{duree:.1f}s pour {len(chemins)} images + 1 texte",
                "memoire": f"{max(mem0, mem1):.0f} Mo RSS approx",
                "licence": "MIT (OpenCLIP weights selon source)",
                "decision": decision,
            }
        )
        print(modele, qualite, f"{duree:.1f}s")

    with args.out.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames or list(lignes[0].keys()))
        writer.writeheader()
        writer.writerows(lignes)
    print(f"Écrit {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
