"""Assemble le ZIP Classroom L2_MaintiDoc_<NomEquipe>."""

from __future__ import annotations

import argparse
import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NOM_EQUIPE = "ESSADIK-FATTAH-FATHALLAH"
DOSSIER = f"L2_MaintiDoc_{NOM_EQUIPE}"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=ROOT / "dist")
    parser.add_argument("--tag", default="v0.2-L2")
    parser.add_argument(
        "--repo",
        default="https://github.com/sskyoz/MaintiDoc_Essadik_Fattah_fathallah",
    )
    args = parser.parse_args()

    staging = args.out / DOSSIER
    if staging.exists():
        shutil.rmtree(staging)
    resultats = staging / f"{DOSSIER}_Resultats"
    captures = resultats / "captures"
    captures.mkdir(parents=True)

    # README
    shutil.copy2(ROOT / "README.md", staging / "README.md")

    # Lien GitHub
    (staging / f"{DOSSIER}_LienGitHub.txt").write_text(
        f"{args.repo}\n{args.tag}\n", encoding="utf-8"
    )

    # Résultats
    for src, dst in [
        (ROOT / "eval" / "questions_test.csv", resultats / "questions_test.csv"),
        (ROOT / "eval" / "benchmark_outils.csv", resultats / "benchmark_outils.csv"),
        (ROOT / "corpus" / "inventaire.csv", resultats / "inventaire.csv"),
        (ROOT / "docs" / "veille" / "sources_veille.csv", resultats / "sources_veille.csv"),
    ]:
        if src.is_file():
            shutil.copy2(src, dst)

    eval_res = ROOT / "eval" / "resultats_evaluation.csv"
    if eval_res.is_file():
        shutil.copy2(eval_res, resultats / "resultats_evaluation.csv")
    else:
        (resultats / "resultats_evaluation.csv").write_text(
            "question_id,mode,success_top5,rang,top_document,top_page,type_question\n",
            encoding="utf-8",
        )

    # Placeholders PDF (à remplacer par exports officiels)
    veille_md = ROOT / "docs" / "veille" / "veille_rag.md"
    (staging / f"{DOSSIER}_Veille.md").write_text(
        veille_md.read_text(encoding="utf-8") if veille_md.is_file() else "",
        encoding="utf-8",
    )
    (staging / f"{DOSSIER}_Rapport.md").write_text(
        "# Rapport L2 (brouillon)\n\nVoir README et docs/decisions.md — "
        "exporter en PDF pour le dépôt Classroom.\n",
        encoding="utf-8",
    )
    (captures / "README.txt").write_text(
        "Ajouter recherche_texte.png, recherche_photo.png, acces_refuse.png\n",
        encoding="utf-8",
    )

    zip_path = args.out / f"{DOSSIER}.zip"
    if zip_path.exists():
        zip_path.unlink()
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for fichier in staging.rglob("*"):
            if fichier.is_file():
                zf.write(fichier, fichier.relative_to(args.out))
    print(f"ZIP : {zip_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
