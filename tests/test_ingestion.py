import json
from pathlib import Path

from maintidoc.ingestion.chunking import decouper_passages
from maintidoc.ingestion.pipeline import ingerer_document


def test_decouper_passages_chevauchement():
    texte = ("Paragraphe A. " * 40) + ("\nParagraphe B. " * 40)
    fragments = list(decouper_passages(texte, taille=120, chevauchement=20))
    assert len(fragments) >= 2
    assert all(fragments)


def test_ingerer_document_texte(tmp_path, monkeypatch):
    # utilise un vrai document inventorié (codes courts)
    monkeypatch.setenv("MAINTIDOC_SKIP", "1")  # no-op garde
    resultat = ingerer_document("codes_alarme_pompe_a", ocr_moteur="rapidocr")
    assert resultat.nombre_elements >= 1
    assert resultat.nombre_passages >= 1
    data = json.loads(resultat.elements_path.read_text(encoding="utf-8"))
    element = data["elements"][0]
    for cle in (
        "document_id",
        "version",
        "page",
        "element_id",
        "type_element",
        "equipement_id",
        "famille",
        "groupes_acces",
    ):
        assert cle in element
    assert "techniciens_pompes" in element["groupes_acces"]
    assert Path(resultat.output_dir / "textes").is_dir()
