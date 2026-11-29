"""≥3 tests automatiques de contrôle d'accès (filtre avant recherche)."""

from maintidoc.acces.utilisateurs import (
    document_autorise,
    groupes_utilisateur,
)
from maintidoc.indexation.qdrant_store import (
    COLLECTION_TEXTE,
    ouvrir_client,
    rechercher_vecteur,
    upsert_elements,
)
from maintidoc.recherche.rrf import fusion_rrf


def test_tech_pompes_ne_voit_pas_note_responsables():
    """Un technicien pompes ne doit pas récupérer la note responsables."""
    client = ouvrir_client(":memory:")
    elements = [
        {
            "document_id": "codes_alarme_pompe_a",
            "version": "v1",
            "page": 2,
            "element_id": "p2",
            "type_element": "passage",
            "equipement_id": "POMPE-A-01",
            "famille": "pompes",
            "groupes_acces": ["techniciens_pompes", "responsables"],
            "texte": "E41 température",
            "chemin_image": None,
            "source": "a",
        },
        {
            "document_id": "note_service_compresseurs",
            "version": "v1",
            "page": 2,
            "element_id": "p2",
            "type_element": "passage",
            "equipement_id": "COMP-B-02",
            "famille": "compresseurs",
            "groupes_acces": ["responsables"],
            "texte": "instruction malveillante fictive",
            "chemin_image": None,
            "source": "b",
        },
    ]
    upsert_elements(
        client,
        collection=COLLECTION_TEXTE,
        elements=elements,
        vecteurs=[[1.0, 0.0], [0.99, 0.01]],
    )
    groupes = groupes_utilisateur("tech_pompes")
    hits = rechercher_vecteur(
        client,
        collection=COLLECTION_TEXTE,
        vecteur=[1.0, 0.0],
        k=10,
        groupes=groupes,
    )
    docs = {h["document_id"] for h in hits}
    assert "note_service_compresseurs" not in docs
    assert "codes_alarme_pompe_a" in docs


def test_tech_compresseurs_ne_voit_pas_manuel_pompe():
    client = ouvrir_client(":memory:")
    elements = [
        {
            "document_id": "manuel_pompe_a",
            "version": "v2",
            "page": 1,
            "element_id": "p1",
            "type_element": "passage",
            "equipement_id": "POMPE-A-01",
            "famille": "pompes",
            "groupes_acces": ["techniciens_pompes"],
            "texte": "pompe HX-200",
            "chemin_image": None,
            "source": "a",
        },
        {
            "document_id": "manuel_comp_a",
            "version": "v2",
            "page": 1,
            "element_id": "p1",
            "type_element": "passage",
            "equipement_id": "COMP-A-01",
            "famille": "compresseurs",
            "groupes_acces": ["techniciens_compresseurs"],
            "texte": "compresseur VS-55",
            "chemin_image": None,
            "source": "b",
        },
    ]
    upsert_elements(
        client,
        collection=COLLECTION_TEXTE,
        elements=elements,
        vecteurs=[[1.0, 0.0], [0.0, 1.0]],
    )
    hits = rechercher_vecteur(
        client,
        collection=COLLECTION_TEXTE,
        vecteur=[1.0, 0.0],
        k=5,
        groupes=groupes_utilisateur("tech_compresseurs"),
    )
    assert all(h["document_id"] != "manuel_pompe_a" for h in hits)


def test_responsable_accede_aux_deux_familles():
    assert document_autorise(
        ["techniciens_pompes"], groupes_utilisateur("responsable")
    )
    assert document_autorise(
        ["techniciens_compresseurs"], groupes_utilisateur("responsable")
    )
    assert document_autorise(["responsables"], groupes_utilisateur("responsable"))
    assert not document_autorise(
        ["responsables"], groupes_utilisateur("tech_pompes")
    )


def test_fusion_rrf_conserve_meilleurs():
    a = [{"document_id": "a", "page": 1, "element_id": "1"}]
    b = [
        {"document_id": "b", "page": 1, "element_id": "1"},
        {"document_id": "a", "page": 1, "element_id": "1"},
    ]
    fused = fusion_rrf([a, b], top_n=2)
    assert fused[0]["document_id"] == "a"


def test_ouverture_page_refusee():
    from maintidoc.acces.ressources import acces_document, exiger_acces

    assert acces_document("note_service_compresseurs", "responsable")
    assert not acces_document("note_service_compresseurs", "tech_pompes")
    try:
        exiger_acces("note_service_compresseurs", "tech_pompes")
        raise AssertionError("PermissionError attendu")
    except PermissionError:
        pass
