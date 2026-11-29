"""Pipeline d'ingestion corpus → éléments recherchables + métadonnées."""

from __future__ import annotations

import json
import shutil
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from maintidoc.ingestion.chunking import (
    CHEVAUCHEMENT,
    TAILLE_PASSAGE,
    decouper_passages,
    element_base,
)
from maintidoc.ingestion.extract import extraire_image_inventaire, extraire_pdf
from maintidoc.ingestion.inventaire import (
    charger_inventaire,
    chemin_fichier,
    dossier_processed,
    fiche,
    groupes_acces,
)
from maintidoc.ingestion.ocr import OcrMoteur, ocr_pages


@dataclass
class ResultatIngestion:
    document_id: str
    output_dir: Path
    elements_path: Path
    nombre_elements: int
    nombre_passages: int
    nombre_tableaux: int
    nombre_figures: int
    ocr_utilise: str | None


def _meta_communes(fiche_doc: dict[str, str]) -> dict[str, Any]:
    return {
        "document_id": fiche_doc["document_id"],
        "version": fiche_doc.get("version", ""),
        "equipement_id": fiche_doc.get("equipement_id", ""),
        "famille": fiche_doc.get("famille_equipement", ""),
        "groupes": groupes_acces(fiche_doc),
        "source": fiche_doc.get("fichier", ""),
    }


def _construire_elements(
    fiche_doc: dict[str, str],
    extraction,
    *,
    ocr_moteur: OcrMoteur | None,
) -> tuple[list[dict[str, Any]], str | None]:
    meta = _meta_communes(fiche_doc)
    elements: list[dict[str, Any]] = []
    ocr_nom: str | None = None

    textes_pages: dict[int, str] = {p.page: p.texte for p in extraction.pages}

    if fiche_doc.get("format") == "pdf_scanne" or (
        ocr_moteur and any(not (p.texte or "").strip() for p in extraction.pages)
    ):
        moteur = ocr_moteur or "rapidocr"
        images_ocr = [
            (p.page, p.rendu_ocr)
            for p in extraction.pages
            if p.rendu_ocr is not None
        ]
        if images_ocr:
            ocr_dir = extraction.output_dir / "ocr"
            ocr_dir.mkdir(parents=True, exist_ok=True)
            resultats = ocr_pages(images_ocr, moteur=moteur)  # type: ignore[arg-type]
            ocr_nom = moteur
            for res in resultats:
                (ocr_dir / f"page_{res.page:03d}.txt").write_text(
                    res.texte, encoding="utf-8"
                )
                if res.texte.strip():
                    textes_pages[res.page] = res.texte

    for page in extraction.pages:
        texte = textes_pages.get(page.page, page.texte) or ""
        for index, fragment in enumerate(
            decouper_passages(
                texte, taille=TAILLE_PASSAGE, chevauchement=CHEVAUCHEMENT
            )
        ):
            elements.append(
                element_base(
                    document_id=meta["document_id"],
                    version=meta["version"],
                    page=page.page,
                    element_id=f"passage_p{page.page}_{index}",
                    type_element="passage",
                    equipement_id=meta["equipement_id"],
                    famille=meta["famille"],
                    groupes=meta["groupes"],
                    texte=fragment,
                    source=str(extraction.source),
                )
            )

        for index, tableau in enumerate(page.tableaux):
            elements.append(
                element_base(
                    document_id=meta["document_id"],
                    version=meta["version"],
                    page=page.page,
                    element_id=f"tableau_p{page.page}_{index}",
                    type_element="tableau",
                    equipement_id=meta["equipement_id"],
                    famille=meta["famille"],
                    groupes=meta["groupes"],
                    texte=tableau,
                    source=str(extraction.source),
                )
            )

        for index, image in enumerate(page.images):
            elements.append(
                element_base(
                    document_id=meta["document_id"],
                    version=meta["version"],
                    page=page.page,
                    element_id=f"figure_p{page.page}_{index}",
                    type_element="figure" if fiche_doc.get("format") != "image" else "photo",
                    equipement_id=meta["equipement_id"],
                    famille=meta["famille"],
                    groupes=meta["groupes"],
                    texte=f"{fiche_doc.get('titre', '')} — page {page.page}",
                    chemin_image=str(image.resolve()),
                    source=str(extraction.source),
                )
            )

        # page entière utile pour les scans courts
        if fiche_doc.get("format") == "pdf_scanne" and texte.strip():
            elements.append(
                element_base(
                    document_id=meta["document_id"],
                    version=meta["version"],
                    page=page.page,
                    element_id=f"page_p{page.page}",
                    type_element="page",
                    equipement_id=meta["equipement_id"],
                    famille=meta["famille"],
                    groupes=meta["groupes"],
                    texte=texte[:2000],
                    chemin_image=str(page.rendu_ocr.resolve()) if page.rendu_ocr else None,
                    source=str(extraction.source),
                )
            )

    return elements, ocr_nom


def ingerer_document(
    document_id: str,
    *,
    corpus: Path | None = None,
    ocr_moteur: OcrMoteur = "rapidocr",
    vider: bool = True,
) -> ResultatIngestion:
    fiche_doc = fiche(document_id, corpus)
    source = chemin_fichier(fiche_doc, corpus)
    output_dir = dossier_processed(document_id)
    if vider and output_dir.exists():
        # conserve embeddings éventuels
        for sous in ("textes", "images", "ocr", "ocr_rendus", "vignettes"):
            cible = output_dir / sous
            if cible.exists():
                shutil.rmtree(cible)
        for nom in ("texte_complet.txt", "elements.json"):
            f = output_dir / nom
            if f.exists():
                try:
                    f.unlink()
                except PermissionError:
                    # Windows : fichier parfois encore ouvert par un autre process
                    pass
    output_dir.mkdir(parents=True, exist_ok=True)

    format_doc = fiche_doc.get("format", "pdf_texte")
    if format_doc == "image":
        extraction = extraire_image_inventaire(document_id, source, output_dir)
        elements, ocr_nom = _construire_elements(
            fiche_doc, extraction, ocr_moteur=None
        )
    else:
        extraction = extraire_pdf(
            document_id,
            source,
            output_dir,
            format_doc=format_doc,
        )
        besoin_ocr = format_doc == "pdf_scanne" or any(
            not p.texte.strip() for p in extraction.pages
        )
        elements, ocr_nom = _construire_elements(
            fiche_doc,
            extraction,
            ocr_moteur=ocr_moteur if besoin_ocr else None,
        )

    elements_path = output_dir / "elements.json"
    payload = {
        "document_id": document_id,
        "version": fiche_doc.get("version", ""),
        "format": format_doc,
        "taille_passage": TAILLE_PASSAGE,
        "chevauchement": CHEVAUCHEMENT,
        "ocr_moteur": ocr_nom,
        "nombre_elements": len(elements),
        "elements": elements,
    }
    elements_path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    return ResultatIngestion(
        document_id=document_id,
        output_dir=output_dir,
        elements_path=elements_path,
        nombre_elements=len(elements),
        nombre_passages=sum(1 for e in elements if e["type_element"] == "passage"),
        nombre_tableaux=sum(1 for e in elements if e["type_element"] == "tableau"),
        nombre_figures=sum(
            1 for e in elements if e["type_element"] in {"figure", "photo"}
        ),
        ocr_utilise=ocr_nom,
    )


def ingerer_corpus(
    corpus: Path | None = None,
    *,
    ocr_moteur: OcrMoteur = "rapidocr",
    document_ids: list[str] | None = None,
) -> dict[str, ResultatIngestion]:
    lignes = charger_inventaire(corpus)
    ids = document_ids or [l["document_id"] for l in lignes]
    resultats: dict[str, ResultatIngestion] = {}
    for doc_id in ids:
        print(f"[ingest] {doc_id} …")
        resultats[doc_id] = ingerer_document(
            doc_id, corpus=corpus, ocr_moteur=ocr_moteur
        )
        r = resultats[doc_id]
        print(
            f"  → {r.nombre_elements} éléments "
            f"(passages={r.nombre_passages}, tableaux={r.nombre_tableaux}, "
            f"figures={r.nombre_figures}, ocr={r.ocr_utilise})"
        )
    return resultats
