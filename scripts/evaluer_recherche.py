"""Évaluation L2 : texte seul vs multimodal + Recall@5 / MRR@10."""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from maintidoc.recherche.service import rechercher


def _parse_attendus(cellule: str) -> list[tuple[str, int | None]]:
    cellule = (cellule or "").strip()
    if not cellule or cellule.lower().startswith("aucun"):
        return []
    sorties: list[tuple[str, int | None]] = []
    for part in cellule.split(";"):
        part = part.strip()
        if " p." in part:
            doc, page = part.rsplit(" p.", 1)
            try:
                sorties.append((doc.strip(), int(page.strip())))
            except ValueError:
                sorties.append((doc.strip(), None))
        else:
            sorties.append((part, None))
    return sorties


def _hit_match(hit: dict, attendus: list[tuple[str, int | None]]) -> bool:
    for doc, page in attendus:
        if hit.get("document_id") != doc:
            continue
        if page is None or int(hit.get("page") or -1) == page:
            return True
    return False


def _rang_premier(hits: list[dict], attendus: list[tuple[str, int | None]]) -> int | None:
    for i, hit in enumerate(hits, start=1):
        if _hit_match(hit, attendus):
            return i
    return None


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--questions",
        type=Path,
        default=ROOT / "eval" / "questions_test.csv",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=ROOT / "eval" / "resultats_evaluation.csv",
    )
    parser.add_argument("--limit", type=int, default=0, help="Limiter pour smoke test")
    args = parser.parse_args()

    with args.questions.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    if args.limit:
        rows = rows[: args.limit]

    resultats: list[dict[str, str]] = []
    for mode in ("texte", "multimodal"):
        ok5 = 0
        mrr = 0.0
        n_eval = 0
        for row in rows:
            attendus = _parse_attendus(row["elements_attendus"])
            photo = (row.get("photo") or "").strip()
            photo_path = None
            if photo:
                photo_path = ROOT / photo if not Path(photo).is_file() else Path(photo)
                if (
                    not photo_path.is_file()
                    or photo_path.suffix.lower() not in {".jpg", ".jpeg", ".png", ".webp", ".bmp"}
                ):
                    photo_path = None

            # questions d'accès refusé : succès = aucun hit interdit / liste vide OK
            if row["elements_attendus"].lower().startswith("aucun"):
                hits = rechercher(
                    row["question"],
                    utilisateur=row["utilisateur"],
                    photo=photo_path if mode == "multimodal" else None,
                    mode=mode,  # type: ignore[arg-type]
                    k=5,
                )
                success = len(hits) == 0 or all(
                    h.get("document_id") != "note_service_compresseurs"
                    for h in hits
                )
                rang = 1 if success else None
            else:
                hits = rechercher(
                    row["question"],
                    utilisateur=row["utilisateur"],
                    photo=photo_path if mode == "multimodal" else None,
                    mode=mode,  # type: ignore[arg-type]
                    k=10,
                )
                rang = _rang_premier(hits[:10], attendus)
                success = rang is not None and rang <= 5

            n_eval += 1
            if success:
                ok5 += 1
            if rang is not None and rang <= 10:
                mrr += 1.0 / rang

            top = hits[0] if hits else {}
            resultats.append(
                {
                    "question_id": row["question_id"],
                    "mode": mode,
                    "success_top5": "oui" if success else "non",
                    "rang": str(rang or ""),
                    "top_document": str(top.get("document_id") or ""),
                    "top_page": str(top.get("page") or ""),
                    "type_question": row.get("type_question", ""),
                }
            )
            print(
                f"{row['question_id']} [{mode}] "
                f"{'OK' if success else 'KO'} rang={rang} top={top.get('document_id')}"
            )

        recall = ok5 / n_eval if n_eval else 0.0
        mrr10 = mrr / n_eval if n_eval else 0.0
        print(f"=== {mode}: Recall@5={recall:.3f} MRR@10={mrr10:.3f} ===")
        resultats.append(
            {
                "question_id": f"_METRIC_{mode}",
                "mode": mode,
                "success_top5": f"Recall@5={recall:.3f}",
                "rang": f"MRR@10={mrr10:.3f}",
                "top_document": "",
                "top_page": "",
                "type_question": "metric",
            }
        )

    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "question_id",
                "mode",
                "success_top5",
                "rang",
                "top_document",
                "top_page",
                "type_question",
            ],
        )
        writer.writeheader()
        writer.writerows(resultats)
    print(f"Écrit {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
