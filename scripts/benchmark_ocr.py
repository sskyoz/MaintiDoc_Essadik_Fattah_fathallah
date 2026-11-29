"""Benchmark OCR ≥2 outils sur les pdf_scanne du corpus.

Critères : qualité (caractères non vides + présence de mots-clés inventaire),
temps, mémoire approximative (RSS), licence.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from maintidoc.ingestion.extract import extraire_pdf
from maintidoc.ingestion.inventaire import charger_inventaire, chemin_fichier, dossier_processed
from maintidoc.ingestion.ocr import ocr_pages


def _rss_mo() -> float:
    try:
        import psutil

        return psutil.Process().memory_info().rss / (1024 * 1024)
    except Exception:  # noqa: BLE001
        return -1.0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--corpus", type=Path, default=ROOT / "corpus")
    parser.add_argument(
        "--out",
        type=Path,
        default=ROOT / "eval" / "benchmark_outils.csv",
    )
    args = parser.parse_args()

    scans = [
        f for f in charger_inventaire(args.corpus) if f.get("format") == "pdf_scanne"
    ]
    if not scans:
        print("Aucun pdf_scanne dans l'inventaire", file=sys.stderr)
        return 1

    moteurs = ["rapidocr", "tesseract"]
    lignes_csv: list[dict[str, str]] = []
    details: dict[str, object] = {}

    for moteur in moteurs:
        mem0 = _rss_mo()
        debut = time.perf_counter()
        caracteres = 0
        pages = 0
        mots_cles_ok = 0
        for fiche in scans:
            doc_id = fiche["document_id"]
            out = dossier_processed(doc_id) / "_bench_ocr" / moteur
            if out.exists():
                import shutil

                shutil.rmtree(out)
            extraction = extraire_pdf(
                doc_id,
                chemin_fichier(fiche, args.corpus),
                out,
                format_doc="pdf_scanne",
            )
            images = [(p.page, p.rendu_ocr) for p in extraction.pages if p.rendu_ocr]
            resultats = ocr_pages(images, moteur=moteur)  # type: ignore[arg-type]
            texte = "\n".join(r.texte for r in resultats)
            caracteres += len(texte)
            pages += len(resultats)
            # mots-clés grossiers issus du titre
            jetons = [t.lower() for t in fiche.get("titre", "").split() if len(t) > 4][:3]
            if jetons and any(j in texte.lower() for j in jetons):
                mots_cles_ok += 1
            details.setdefault(moteur, {})[doc_id] = {
                "pages": len(resultats),
                "caracteres": len(texte),
                "apercu": texte[:240],
            }
        duree = time.perf_counter() - debut
        mem1 = _rss_mo()
        qualite = (
            f"{mots_cles_ok}/{len(scans)} docs avec mots-clés titre ; "
            f"{caracteres} caractères / {pages} pages"
        )
        licence = "Apache-2.0"
        # RapidOCR retenu par défaut : 100 % Python/ONNX, sans binaire système.
        # Tesseract souvent plus rapide mais nécessite une install OS + tessdata.
        decision = (
            "Retenu (portabilité clone / CI)"
            if moteur == "rapidocr"
            else "Écarté comme défaut (binaire Tesseract + tessdata requis)"
        )
        lignes_csv.append(
            {
                "composant": "OCR",
                "option": moteur,
                "qualite": qualite,
                "temps": f"{duree:.1f}s pour {len(scans)} pdf_scanne",
                "memoire": f"{max(mem0, mem1):.0f} Mo RSS approx",
                "licence": licence,
                "decision": decision,
            }
        )
        print(moteur, qualite, f"{duree:.1f}s")

    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "composant",
                "option",
                "qualite",
                "temps",
                "memoire",
                "licence",
                "decision",
            ],
        )
        writer.writeheader()
        writer.writerows(lignes_csv)

    (args.out.parent / "benchmark_ocr_detail.json").write_text(
        json.dumps(details, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"Écrit {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
