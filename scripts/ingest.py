"""Ingestion unique du corpus MaintiDoc (livrable 2).

Usage :
  python scripts/ingest.py --corpus corpus/
  python scripts/ingest.py --corpus corpus/ --document proc_vidange_pompe_a_v1
  python scripts/ingest.py --corpus corpus/ --ocr tesseract
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from maintidoc.ingestion.pipeline import ingerer_corpus, ingerer_document


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Ingestion corpus MaintiDoc L2")
    parser.add_argument(
        "--corpus",
        type=Path,
        default=ROOT / "corpus",
        help="Dossier corpus (contient inventaire.csv et raw/)",
    )
    parser.add_argument("--document", help="Un seul document_id")
    parser.add_argument(
        "--ocr",
        choices=["rapidocr", "tesseract"],
        default="rapidocr",
        help="Moteur OCR pour les pdf_scanne",
    )
    args = parser.parse_args(argv)

    corpus = args.corpus
    if not (corpus / "inventaire.csv").is_file():
        print(f"inventaire.csv introuvable dans {corpus}", file=sys.stderr)
        return 2

    if args.document:
        resultat = ingerer_document(
            args.document, corpus=corpus, ocr_moteur=args.ocr
        )
        print(json.dumps({
            "document_id": resultat.document_id,
            "elements": resultat.nombre_elements,
            "passages": resultat.nombre_passages,
            "tableaux": resultat.nombre_tableaux,
            "figures": resultat.nombre_figures,
            "ocr": resultat.ocr_utilise,
            "sortie": str(resultat.elements_path),
        }, ensure_ascii=False, indent=2))
        return 0

    stats = ingerer_corpus(corpus, ocr_moteur=args.ocr)
    resume = {
        doc: {
            "elements": r.nombre_elements,
            "passages": r.nombre_passages,
            "tableaux": r.nombre_tableaux,
            "figures": r.nombre_figures,
            "ocr": r.ocr_utilise,
        }
        for doc, r in stats.items()
    }
    total = sum(v["elements"] for v in resume.values())
    print(json.dumps({"documents": len(resume), "elements_total": total, "detail": resume}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
