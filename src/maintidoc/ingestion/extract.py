"""Extraction PyMuPDF : texte, tableaux, images, rendus pour OCR."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class PageExtraite:
    page: int
    texte: str
    tableaux: list[str] = field(default_factory=list)
    images: list[Path] = field(default_factory=list)
    rendu_ocr: Path | None = None


@dataclass
class ExtractionDocument:
    document_id: str
    source: Path
    output_dir: Path
    pages: list[PageExtraite]
    format_doc: str


def extraire_pdf(
    document_id: str,
    pdf: Path,
    output_dir: Path,
    *,
    format_doc: str = "pdf_texte",
    dpi_ocr: int = 200,
) -> ExtractionDocument:
    import pymupdf

    text_dir = output_dir / "textes"
    image_dir = output_dir / "images"
    ocr_dir = output_dir / "ocr_rendus"
    text_dir.mkdir(parents=True, exist_ok=True)
    image_dir.mkdir(parents=True, exist_ok=True)

    pages: list[PageExtraite] = []
    with pymupdf.open(pdf) as document:
        for numero, page in enumerate(document, start=1):
            texte = page.get_text("text", sort=True) or ""
            (text_dir / f"page_{numero:03d}.txt").write_text(texte, encoding="utf-8")

            tableaux: list[str] = []
            try:
                trouve = page.find_tables()
                for index, table in enumerate(trouve.tables):
                    try:
                        data = table.extract()
                    except Exception:  # noqa: BLE001
                        continue
                    lignes = [
                        " | ".join(str(cell or "").strip() for cell in row)
                        for row in data
                        if row
                    ]
                    bloc = "\n".join(l for l in lignes if l.strip())
                    if bloc.strip():
                        tableaux.append(bloc)
            except Exception:  # noqa: BLE001 — find_tables pas toujours dispo
                pass

            images_page: list[Path] = []
            vues: set[int] = set()
            for info in page.get_images(full=True):
                xref = info[0]
                if xref in vues:
                    continue
                vues.add(xref)
                try:
                    image = document.extract_image(xref)
                    if not image:
                        continue
                    cible = image_dir / f"page_{numero:03d}_image_{xref}.{image['ext']}"
                    cible.write_bytes(image["image"])
                    images_page.append(cible)
                except Exception as err:  # noqa: BLE001
                    print(f"Image ignorée p.{numero} xref={xref}: {err}")

            rendu: Path | None = None
            if format_doc == "pdf_scanne" or not texte.strip():
                ocr_dir.mkdir(parents=True, exist_ok=True)
                pix = page.get_pixmap(dpi=dpi_ocr)
                rendu = ocr_dir / f"page_{numero:03d}.png"
                pix.save(str(rendu))

            pages.append(
                PageExtraite(
                    page=numero,
                    texte=texte,
                    tableaux=tableaux,
                    images=images_page,
                    rendu_ocr=rendu,
                )
            )

    complet = "\n\n".join(
        f"===== PAGE {p.page} =====\n\n{p.texte}" for p in pages
    )
    (output_dir / "texte_complet.txt").write_text(complet, encoding="utf-8")
    return ExtractionDocument(
        document_id=document_id,
        source=pdf,
        output_dir=output_dir,
        pages=pages,
        format_doc=format_doc,
    )


def extraire_image_inventaire(
    document_id: str,
    image: Path,
    output_dir: Path,
) -> ExtractionDocument:
    image_dir = output_dir / "images"
    image_dir.mkdir(parents=True, exist_ok=True)
    cible = image_dir / image.name
    if image.resolve() != cible.resolve():
        cible.write_bytes(image.read_bytes())
    page = PageExtraite(page=1, texte="", tableaux=[], images=[cible], rendu_ocr=None)
    (output_dir / "texte_complet.txt").write_text("", encoding="utf-8")
    return ExtractionDocument(
        document_id=document_id,
        source=image,
        output_dir=output_dir,
        pages=[page],
        format_doc="image",
    )
