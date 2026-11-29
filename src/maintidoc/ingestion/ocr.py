"""OCR local pour documents scannés (benchmark ≥2 outils)."""

from __future__ import annotations

import os
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Literal

OcrMoteur = Literal["rapidocr", "tesseract"]


@dataclass
class ResultatOcrPage:
    page: int
    texte: str
    moteur: str
    secondes: float


def _chemin_tesseract() -> str | None:
    env = os.environ.get("TESSERACT_CMD")
    if env and Path(env).is_file():
        return env
    candidats = [
        Path(r"C:\Program Files\Tesseract-OCR\tesseract.exe"),
        Path(r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe"),
        Path("/usr/bin/tesseract"),
        Path("/usr/local/bin/tesseract"),
    ]
    for chemin in candidats:
        if chemin.is_file():
            return str(chemin)
    return None


def ocr_rapidocr(image_path: Path) -> str:
    from rapidocr_onnxruntime import RapidOCR

    moteur = RapidOCR()
    resultat, _ = moteur(str(image_path))
    if not resultat:
        return ""
    return "\n".join(ligne[1] for ligne in resultat if len(ligne) > 1)


def ocr_tesseract(image_path: Path, *, langue: str | None = None) -> str:
    import pytesseract
    from PIL import Image

    cmd = _chemin_tesseract()
    if cmd:
        pytesseract.pytesseract.tesseract_cmd = cmd
    if langue is None:
        tessdata = Path(cmd).parent / "tessdata" if cmd else None
        if tessdata and (tessdata / "fra.traineddata").is_file():
            langue = "fra+eng"
        else:
            langue = "eng"
    with Image.open(image_path) as image:
        return pytesseract.image_to_string(image, lang=langue) or ""


MOTEURS: dict[str, Callable[[Path], str]] = {
    "rapidocr": ocr_rapidocr,
    "tesseract": ocr_tesseract,
}


def ocr_image(image_path: Path, moteur: OcrMoteur = "rapidocr") -> ResultatOcrPage:
    if moteur not in MOTEURS:
        raise ValueError(f"Moteur OCR inconnu : {moteur}")
    debut = time.perf_counter()
    texte = MOTEURS[moteur](image_path)
    return ResultatOcrPage(
        page=-1,
        texte=texte.strip(),
        moteur=moteur,
        secondes=time.perf_counter() - debut,
    )


def ocr_pages(
    images: list[tuple[int, Path]],
    *,
    moteur: OcrMoteur = "rapidocr",
) -> list[ResultatOcrPage]:
    sorties: list[ResultatOcrPage] = []
    for page, chemin in images:
        resultat = ocr_image(chemin, moteur=moteur)
        sorties.append(
            ResultatOcrPage(
                page=page,
                texte=resultat.texte,
                moteur=resultat.moteur,
                secondes=resultat.secondes,
            )
        )
    return sorties
