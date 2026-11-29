"""Assemble le ZIP Classroom exact (section 3 des consignes L2)."""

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
    # conserver PDFs et captures déjà générés dans staging
    rapport = staging / f"{DOSSIER}_Rapport.pdf"
    veille = staging / f"{DOSSIER}_Veille.pdf"
    captures_src = staging / f"{DOSSIER}_Resultats" / "captures"

    tmp_keep = args.out / "_keep_l2"
    if tmp_keep.exists():
        shutil.rmtree(tmp_keep)
    tmp_keep.mkdir(parents=True)
    if rapport.is_file():
        shutil.copy2(rapport, tmp_keep / rapport.name)
    if veille.is_file():
        shutil.copy2(veille, tmp_keep / veille.name)
    if captures_src.is_dir():
        shutil.copytree(captures_src, tmp_keep / "captures")

    if staging.exists():
        shutil.rmtree(staging)
    resultats = staging / f"{DOSSIER}_Resultats"
    captures = resultats / "captures"
    captures.mkdir(parents=True)

    shutil.copy2(ROOT / "README.md", staging / "README.md")
    (staging / f"{DOSSIER}_LienGitHub.txt").write_text(
        f"{args.repo}\n{args.tag}\n", encoding="utf-8"
    )

    for src, dst in [
        (ROOT / "eval" / "questions_test.csv", resultats / "questions_test.csv"),
        (ROOT / "eval" / "benchmark_outils.csv", resultats / "benchmark_outils.csv"),
        (ROOT / "corpus" / "inventaire.csv", resultats / "inventaire.csv"),
        (
            ROOT / "docs" / "veille" / "sources_veille.csv",
            resultats / "sources_veille.csv",
        ),
        (
            ROOT / "eval" / "resultats_evaluation.csv",
            resultats / "resultats_evaluation.csv",
        ),
        (ROOT / "eval" / "analyse_echecs.md", resultats / "analyse_echecs.md"),
    ]:
        if src.is_file():
            shutil.copy2(src, dst)

    # restaurer PDF + captures
    if (tmp_keep / f"{DOSSIER}_Rapport.pdf").is_file():
        shutil.copy2(tmp_keep / f"{DOSSIER}_Rapport.pdf", staging / f"{DOSSIER}_Rapport.pdf")
    if (tmp_keep / f"{DOSSIER}_Veille.pdf").is_file():
        shutil.copy2(tmp_keep / f"{DOSSIER}_Veille.pdf", staging / f"{DOSSIER}_Veille.pdf")
    if (tmp_keep / "captures").is_dir():
        for f in (tmp_keep / "captures").iterdir():
            if f.is_file():
                shutil.copy2(f, captures / f.name)

    manquants = []
    for requis in [
        staging / f"{DOSSIER}_Rapport.pdf",
        staging / f"{DOSSIER}_Veille.pdf",
        staging / f"{DOSSIER}_LienGitHub.txt",
        staging / "README.md",
        captures / "recherche_texte.png",
        captures / "recherche_photo.png",
        captures / "acces_refuse.png",
        resultats / "questions_test.csv",
        resultats / "resultats_evaluation.csv",
        resultats / "inventaire.csv",
        resultats / "sources_veille.csv",
        resultats / "benchmark_outils.csv",
    ]:
        if not requis.is_file():
            manquants.append(str(requis))

    zip_path = args.out / f"{DOSSIER}.zip"
    if zip_path.exists():
        zip_path.unlink()
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for fichier in staging.rglob("*"):
            if fichier.is_file():
                zf.write(fichier, fichier.relative_to(args.out))

    shutil.rmtree(tmp_keep, ignore_errors=True)
    print(f"ZIP : {zip_path}")
    if manquants:
        print("MANQUANTS:")
        for m in manquants:
            print(" -", m)
        return 1
    print("ZIP Classroom complet (section 3 OK)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
