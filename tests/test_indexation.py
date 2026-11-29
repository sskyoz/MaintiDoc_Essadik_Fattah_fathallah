import json
from pathlib import Path

from maintidoc.indexation.qdrant_store import (
    COLLECTION_TEXTE,
    ouvrir_client,
    rechercher_vecteur,
    upsert_elements,
)


def test_upsert_et_filtre_groupe():
    client = ouvrir_client(":memory:")
    elements = [
        {
            "document_id": "codes_alarme_pompe_a",
            "version": "v1",
            "page": 2,
            "element_id": "passage_p2_0",
            "type_element": "passage",
            "equipement_id": "POMPE-A-01",
            "famille": "pompes",
            "groupes_acces": ["techniciens_pompes"],
            "texte": "E41 température de palier",
            "chemin_image": None,
            "source": "x",
        },
        {
            "document_id": "note_service_compresseurs",
            "version": "v1",
            "page": 1,
            "element_id": "passage_p1_0",
            "type_element": "passage",
            "equipement_id": "COMP-B-02",
            "famille": "compresseurs",
            "groupes_acces": ["responsables"],
            "texte": "note confidentielle",
            "chemin_image": None,
            "source": "y",
        },
    ]
    vecteurs = [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0]]
    assert upsert_elements(
        client, collection=COLLECTION_TEXTE, elements=elements, vecteurs=vecteurs
    ) == 2

    hits = rechercher_vecteur(
        client,
        collection=COLLECTION_TEXTE,
        vecteur=[1.0, 0.0, 0.0],
        k=5,
        groupes=["techniciens_pompes"],
    )
    assert len(hits) == 1
    assert hits[0]["document_id"] == "codes_alarme_pompe_a"
