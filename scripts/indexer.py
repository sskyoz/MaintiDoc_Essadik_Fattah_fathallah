"""Indexe les éléments ingérés dans Qdrant (texte BGE-M3 + images CLIP).

Usage :
  python scripts/indexer.py --document codes_alarme_pompe_a
  python scripts/indexer.py --tout
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from maintidoc.indexation.encodeurs import CLIP_MODELE, CLIP_PRETRAINED, TEXTE_MODELE
from maintidoc.indexation.pipeline import indexer_corpus, indexer_document
from maintidoc.indexation.qdrant_store import dossier_qdrant


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--document", help="document_id unique")
    parser.add_argument("--tout", action="store_true")
    args = parser.parse_args()
    if not args.tout and not args.document:
        parser.error("Indiquez --document ID ou --tout")

    debut = time.perf_counter()
    print(f"Qdrant : {dossier_qdrant()}")
    print(f"Texte : {TEXTE_MODELE}")
    print(f"CLIP  : {CLIP_MODELE} / {CLIP_PRETRAINED}")

    if args.document:
        r = indexer_document(args.document)
        print(json.dumps(r.__dict__, ensure_ascii=False, indent=2))
    else:
        stats = indexer_corpus()
        print(
            json.dumps(
                {
                    "documents": len(stats),
                    "texte": sum(s.texte for s in stats.values()),
                    "images": sum(s.images for s in stats.values()),
                    "secondes": round(time.perf_counter() - debut, 1),
                },
                ensure_ascii=False,
                indent=2,
            )
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
