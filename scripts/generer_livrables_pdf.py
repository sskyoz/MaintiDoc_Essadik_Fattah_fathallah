"""Génère Rapport (8–12 p.) et Veille (3–4 p.) PDF Classroom."""

from __future__ import annotations

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    Image,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

ROOT = Path(__file__).resolve().parents[1]
NOM = "ESSADIK-FATTAH-FATHALLAH"
OUT = ROOT / "dist" / f"L2_MaintiDoc_{NOM}"
CAPTURES = OUT / f"L2_MaintiDoc_{NOM}_Resultats" / "captures"


def styles():
    base = getSampleStyleSheet()
    return {
        "cover": ParagraphStyle(
            "cover", parent=base["Title"], fontName="Helvetica-Bold",
            fontSize=20, leading=24, alignment=TA_CENTER, spaceAfter=14,
        ),
        "subtitle": ParagraphStyle(
            "subtitle", parent=base["Normal"], fontName="Helvetica",
            fontSize=11, leading=15, alignment=TA_CENTER,
            textColor=colors.HexColor("#333333"), spaceAfter=7,
        ),
        "h1": ParagraphStyle(
            "h1", parent=base["Heading1"], fontName="Helvetica-Bold",
            fontSize=14, leading=18, spaceBefore=16, spaceAfter=10,
            textColor=colors.HexColor("#1a1a1a"),
        ),
        "h2": ParagraphStyle(
            "h2", parent=base["Heading2"], fontName="Helvetica-Bold",
            fontSize=11.5, leading=15, spaceBefore=12, spaceAfter=6,
        ),
        "body": ParagraphStyle(
            "body", parent=base["Normal"], fontName="Helvetica",
            fontSize=10, leading=14, alignment=TA_JUSTIFY, spaceAfter=8,
        ),
        "small": ParagraphStyle(
            "small", parent=base["Normal"], fontName="Helvetica",
            fontSize=9, leading=12, alignment=TA_JUSTIFY, spaceAfter=5,
        ),
        "caption": ParagraphStyle(
            "caption", parent=base["Normal"], fontName="Helvetica-Oblique",
            fontSize=8.5, leading=11, alignment=TA_CENTER,
            textColor=colors.HexColor("#444444"), spaceBefore=3, spaceAfter=10,
        ),
    }


def table(data, col_widths=None):
    t = Table(data, colWidths=col_widths, repeatRows=1)
    t.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f4e79")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#888888")),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f2f6fa")]),
            ("LEFTPADDING", (0, 0), (-1, -1), 4),
            ("RIGHTPADDING", (0, 0), (-1, -1), 4),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ])
    )
    return t


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.HexColor("#666666"))
    canvas.drawString(2 * cm, 1.2 * cm, f"MaintiDoc L2 — {NOM}")
    canvas.drawRightString(A4[0] - 2 * cm, 1.2 * cm, f"page {doc.page}")
    canvas.restoreState()


def _img(path: Path, width=16 * cm):
    if not path.is_file():
        return Paragraph(f"[capture manquante : {path.name}]", styles()["caption"])
    im = Image(str(path))
    ratio = im.imageHeight / float(im.imageWidth)
    im.drawWidth = width
    im.drawHeight = width * ratio
    return im


def build_rapport(path: Path) -> None:
    s = styles()
    doc = SimpleDocTemplate(
        str(path), pagesize=A4,
        leftMargin=2 * cm, rightMargin=2 * cm,
        topMargin=1.7 * cm, bottomMargin=1.7 * cm,
        title=f"L2_MaintiDoc_{NOM}_Rapport", author=NOM,
    )
    story = []

    # Couverture
    story.append(Spacer(1, 2.5 * cm))
    story.append(Paragraph("MaintiDoc", s["cover"]))
    story.append(Paragraph(
        "Livrable 2 — RAG multimodal :<br/>ingestion, recherche et contrôle d'accès",
        s["subtitle"],
    ))
    story.append(Spacer(1, 0.4 * cm))
    story.append(Paragraph("Module IA générative multimodale — EMSI 2026", s["subtitle"]))
    story.append(Paragraph("@Prof-MariamCHERRABI · consignes du 23 novembre 2026", s["subtitle"]))
    story.append(Spacer(1, 0.8 * cm))
    story.append(Paragraph(f"Équipe : <b>{NOM}</b>", s["subtitle"]))
    story.append(Paragraph("Tag Git rendu : <b>v0.2-L2</b>", s["subtitle"]))
    story.append(Paragraph(
        "https://github.com/sskyoz/MaintiDoc_Essadik_Fattah_fathallah",
        s["subtitle"],
    ))
    story.append(Spacer(1, 1.4 * cm))
    story.append(Paragraph(
        "Ce rapport présente le système de recherche documentaire multimodal livré en semaine 2. "
        "Il part du corpus et de l'architecture du livrable 1, décrit les choix d'ingestion et "
        "d'indexation, le contrôle d'accès, l'évaluation quantitative (Recall@5, MRR@10) et les "
        "limites observées. <b>La génération de réponse par modèle vision-langage n'est pas "
        "demandée dans ce livrable</b> (semaine 3).",
        s["body"],
    ))
    story.append(PageBreak())

    # 1
    story.append(Paragraph("1. Architecture et écarts par rapport au livrable 1", s["h1"]))
    story.append(Paragraph(
        "Le livrable 1 a constitué un corpus synthétique de maintenance (38 documents, deux "
        "familles d'équipements — pompes et compresseurs —, inventaire CSV, groupes d'accès, "
        "pièges d'évaluation PIEGE-01 à PIEGE-05) et une architecture cible Docker Compose "
        "(Qdrant, PostgreSQL, RustFS compatible S3). Le livrable 2 transforme ce capital en "
        "chaîne de recherche sourcée : chaque résultat renvoie un document, une page et un "
        "type d'élément réellement indexés.",
        s["body"],
    ))
    story.append(Paragraph("1.1 Chaîne technique livrée", s["h2"]))
    story.append(Paragraph(
        "<b>1.</b> <font face='Courier'>python scripts/ingest.py --corpus corpus/</font> "
        "extrait texte, tableaux et figures (PyMuPDF), OCR les pdf_scanne, découpe et attache "
        "les métadonnées inventaire → <font face='Courier'>data/processed/&lt;id&gt;/elements.json</font>.<br/>"
        "<b>2.</b> <font face='Courier'>python scripts/indexer.py</font> encode les passages avec "
        "BGE-M3 et les figures/photos avec OpenCLIP, puis upsert dans deux collections Qdrant "
        "(<font face='Courier'>maintidoc_texte</font>, <font face='Courier'>maintidoc_images</font>) "
        "avec payload ACL.<br/>"
        "<b>3.</b> La recherche combine listes texte / visuelle / photo, fusionne par RRF, "
        "restitué via FastAPI (<font face='Courier'>POST /search</font>) et Streamlit.",
        s["body"],
    ))
    story.append(Paragraph("1.2 Écarts justifiés", s["h2"]))
    story.append(table(
        [
            ["Écart", "Attendu L1 / cahier", "Décision L2", "Justification"],
            ["Base vectorielle", "Qdrant (cible) ; notebook = Chroma",
             "Qdrant embarqué data/qdrant_l2 ou URL Docker",
             "Cahier respecté ; embarqué si Docker indisponible"],
            ["Fichiers objet", "MinIO",
             "RustFS dans compose ; chemins locaux pour figures L2",
             "API S3 ; démo L2 sans dépendance runtime MinIO"],
            ["OCR", "outil non fixé → benchmark",
             "RapidOCR défaut ; Tesseract 5.4 comparé",
             "Portabilité clone/CI sans binaire OS"],
            ["Encodeur image", "CLIP multilingue non fixé → benchmark",
             "OpenCLIP ViT-B-32 / laion2b_s34b_b79k",
             "Déjà validé en smoke test cours ; FR via texte CLIP"],
            ["Texte dense", "BGE-M3 ou équivalent",
             "BAAI/bge-m3 (Sentence-Transformers 6.3)",
             "Conforme cahier, multilingue FR/EN"],
            ["Génération VLM", "Semaine 3", "Non livrée", "Hors périmètre L2"],
            ["GPU", "VLM 7B envisagé", "CPU pour index/recherche",
             "Pas de CUDA sur la machine de rendu"],
        ],
        col_widths=[2.6 * cm, 3.8 * cm, 4.4 * cm, 5.2 * cm],
    ))
    story.append(Paragraph("Table 1 — Écarts L1 → L2.", s["caption"]))
    story.append(Paragraph(
        "Un écart pédagogique notable : le notebook du cours introduisait ChromaDB. "
        "Après une première expérimentation, l'équipe a basculé vers Qdrant pour coller au "
        "cahier des charges global ; les scripts Chroma restent en redirect déprécié.",
        s["body"],
    ))
    story.append(PageBreak())

    # 2
    story.append(Paragraph("2. Résumé de la veille", s["h1"]))
    story.append(Paragraph(
        "La veille séparée (3–4 pages) a été menée du 25 au 29 novembre 2026 à partir de "
        "documentation officielle et d'articles (Qdrant, BGE-M3, CLIP/OpenCLIP, RRF, "
        "Sentence-Transformers). Quatre décisions sont directement visibles dans le code L2 :",
        s["body"],
    ))
    story.append(Paragraph(
        "1. <b>Découpage hybride</b> — passages ~500 caractères avec chevauchement 80, plus "
        "éléments tableau et figure séparés, pour ne pas casser les codes d'alarme.<br/>"
        "2. <b>Double index</b> — BGE-M3 pour le jargon technique ; OpenCLIP pour les panneaux "
        "et schémas, plutôt qu'un encodeur unique.<br/>"
        "3. <b>ACL avant kNN</b> — filtre payload Qdrant sur groupes_acces, jamais un simple "
        "masquage après affichage.<br/>"
        "4. <b>Fusion RRF</b> — combinaison des listes texte / image / photo sans calibrage de "
        "scores ; reranker et BM25 reportés en semaine 5 ; captioning VLM écarté (semaine 3).",
        s["body"],
    ))
    story.append(Paragraph(
        f"Détail des fiches, tableau de synthèse et bibliographie : "
        f"<i>L2_MaintiDoc_{NOM}_Veille.pdf</i> et <i>sources_veille.csv</i>.",
        s["body"],
    ))

    # 3
    story.append(Paragraph("3. Choix d'ingestion", s["h1"]))
    story.append(Paragraph("3.1 Pipeline unique", s["h2"]))
    story.append(Paragraph(
        "Commande de référence : <font face='Courier'>python scripts/ingest.py --corpus corpus/</font>. "
        "Le script lit inventaire.csv, résout chaque fichier sous corpus/raw/, et écrit pour chaque "
        "document_id un dossier data/processed/&lt;id&gt;/ contenant textes extraits, images, "
        "éventuels rendus OCR et elements.json. Relancer l'ingestion est idempotent au niveau "
        "des artefacts texte/images (les embeddings Qdrant se régénèrent ensuite via indexer.py).",
        s["body"],
    ))
    story.append(Paragraph("3.2 OCR des documents scannés", s["h2"]))
    story.append(Paragraph(
        "Deux documents inventoriés en format pdf_scanne "
        "(proc_vidange_pompe_a_v1, fiche_securite_generale_pompes) n'ont pas de couche texte. "
        "Chaque page est rendue à 200 dpi puis passée à RapidOCR ou Tesseract. "
        "Benchmark sur la même machine :",
        s["body"],
    ))
    story.append(table(
        [
            ["Option", "Qualité", "Temps", "Mémoire", "Licence", "Décision"],
            ["RapidOCR", "2/2 docs ; 4742 car./6 p.", "78,2 s", "~232 Mo", "Apache-2.0",
             "Retenu (portabilité)"],
            ["Tesseract 5.4", "2/2 docs ; 5157 car./6 p.", "25,4 s", "~271 Mo", "Apache-2.0",
             "Écarté comme défaut OS"],
        ],
        col_widths=[2.8 * cm, 3.8 * cm, 2.2 * cm, 2.4 * cm, 2.4 * cm, 3.4 * cm],
    ))
    story.append(Paragraph("Table 2 — Benchmark OCR (critères consignes).", s["caption"]))
    story.append(Paragraph("3.3 Découpage et métadonnées", s["h2"]))
    story.append(Paragraph(
        "La taille de 500 caractères a été retenue après essais sur les fiches codes d'alarme : "
        "elle permet de garder dans un même passage le code (E41), la désignation et le seuil "
        "(80 °C), tout en restant dans une fenêtre confortable pour BGE-M3. Le chevauchement "
        "de 80 caractères limite les coupures en milieu de ligne de tableau. "
        "PyMuPDF find_tables produit des éléments type=tableau ; les images extraites et les "
        "photos inventaire deviennent type=figure ou photo.",
        s["body"],
    ))
    story.append(Paragraph(
        "Métadonnées systématiques (issues de inventaire.csv) : document_id, version, page, "
        "element_id, type_element, equipement_id, famille, groupes_acces, texte, chemin_image, "
        "source. <b>Bilan mesuré</b> : 38 documents → <b>654 éléments</b> recherchables.",
        s["body"],
    ))
    story.append(Paragraph("3.4 Exemple d'élément indexé", s["h2"]))
    story.append(Paragraph(
        "<b>document_id</b>=codes_alarme_pompe_a · <b>version</b>=v1.1 (2025-02) · "
        "<b>page</b>=2 · <b>element_id</b>=passage_p2_1 · <b>type</b>=passage · "
        "<b>équipement</b>=POMPE-A-01 · <b>groupes</b>=[techniciens_pompes ; responsables].<br/><br/>"
        "Extrait : « E33 Vibration élevée … E41 Température de palier élevée 80 °C Orange Alerte "
        "… E42 … 95 °C Rouge Arrêt … E57 Fuite de la garniture … ».<br/><br/>"
        "Cet élément illustre à la fois le découpage (plusieurs codes voisins), la métadonnée "
        "d'accès et le piège PIEGE-04 (seuil 80 °C ici vs 85 °C dans manuel_pompe_a).",
        s["small"],
    ))
    story.append(PageBreak())

    # 4
    story.append(Paragraph("4. Indexation et recherche", s["h1"]))
    story.append(Paragraph("4.1 Modèles et stockage", s["h2"]))
    story.append(table(
        [
            ["Rôle", "Modèle / version", "Collection Qdrant", "Dim. typique"],
            ["Texte", "BAAI/bge-m3 · ST 6.3", "maintidoc_texte", "1024"],
            ["Images", "OpenCLIP ViT-B-32 · laion2b_s34b_b79k", "maintidoc_images", "512"],
        ],
        col_widths=[3 * cm, 7.5 * cm, 4.5 * cm, 2 * cm],
    ))
    story.append(Paragraph("Table 3 — Modèles figés sur le tag v0.2-L2.", s["caption"]))
    story.append(Paragraph(
        "Le payload de chaque point contient document_id, page, element_id, type_element, "
        "equipement_id, famille, groupes_acces, texte et chemin_image. "
        "Temps d'indexation observé (CPU, modèles déjà en cache) : environ <b>7 minutes</b> "
        "pour le sous-ensemble d'évaluation (16 documents, 194 vecteurs texte + 23 images). "
        "La commande <font face='Courier'>indexer.py --tout</font> couvre l'intégralité du corpus.",
        s["body"],
    ))
    story.append(Paragraph("4.2 Recherche multimodale", s["h2"]))
    story.append(Paragraph(
        "Algorithme : (1) encoder la question avec BGE-M3 et interroger maintidoc_texte "
        "avec filtre groupes ; (2) en mode multimodal, encoder aussi la question dans l'espace "
        "CLIP et interroger maintidoc_images ; (3) si une photo est fournie, encoder l'image "
        "et rechercher des figures proches ; (4) fusionner les listes par Reciprocal Rank Fusion "
        "(k=60) ; (5) renvoyer le top-5 avec document, page, type, extrait/miniature et score_rrf. "
        "Aucun reranker n'est appliqué (conforme aux consignes L2).",
        s["body"],
    ))
    story.append(Paragraph(
        "Interfaces : API FastAPI (<font face='Courier'>uvicorn maintidoc.recherche.api:app</font>) "
        "et page Streamlit (<font face='Courier'>streamlit run src/maintidoc/recherche/ui_streamlit.py</font>).",
        s["body"],
    ))
    story.append(Paragraph("4.3 Lecture du benchmark OCR pour l'indexation", s["h2"]))
    story.append(Paragraph(
        "Le choix RapidOCR impacte la qualité des passages issus des scans : le texte OCR "
        "est ensuite vectorisé comme n'importe quel passage. Un OCR plus bruité dégrade le "
        "Recall sur les procédures scannées (couple de vidange v1). C'est un levier d'amélioration "
        "identifié pour la semaine 5 (hybride lexical + éventuellement Tesseract en option locale).",
        s["body"],
    ))

    # 5
    story.append(Paragraph("5. Contrôle d'accès", s["h1"]))
    story.append(Paragraph(
        "Fichier <font face='Courier'>config/utilisateurs.yaml</font> : "
        "tech_pompes → {techniciens_pompes} ; tech_compresseurs → {techniciens_compresseurs} ; "
        "responsable → union des trois groupes. "
        "Lors d'une recherche, les groupes de l'utilisateur sont résolus puis injectés dans le "
        "filtre Qdrant <font face='Courier'>FieldCondition(groupes_acces, MatchAny)</font> "
        "<b>avant</b> query_points. Un document hors groupe ne peut donc pas apparaître dans le "
        "top-k interne. L'ouverture explicite d'une page/image passe par "
        "<font face='Courier'>exiger_acces</font>, qui lève PermissionError si aucun groupe commun.",
        s["body"],
    ))
    story.append(Paragraph(
        "Preuves automatiques : <font face='Courier'>pytest tests/test_acces.py</font> (5 tests) "
        "— technicien pompes ≠ note_service_compresseurs ; technicien compresseurs ≠ manuel_pompe_a ; "
        "responsable autorisé sur les deux familles ; ouverture refusée sans droit. "
        "Tous verts sur v0.2-L2. La capture acces_refuse.png illustre le scénario Q09.",
        s["body"],
    ))
    story.append(PageBreak())

    # 6
    story.append(Paragraph("6. Résultats de l'évaluation", s["h1"]))
    story.append(Paragraph(
        "Jeu de 20 questions rédigées par l'équipe (eval/questions_test.csv) : questions texte, "
        "≥5 avec photo, cas ambigus (E41 pompe vs compresseur), contradictoires (seuils 80/85 °C, "
        "couples 18/25 N·m) et d'accès. Script : "
        "<font face='Courier'>python scripts/evaluer_recherche.py</font>.",
        s["body"],
    ))
    story.append(table(
        [
            ["Configuration", "Recall@5", "MRR@10", "Lecture"],
            ["Texte seul", "0,500", "0,348", "Solide sur codes/historique ; confusions manuel↔codes"],
            ["Multimodal (RRF)", "0,700", "0,373", "+0,20 Recall ; gain net sur questions photo"],
        ],
        col_widths=[4.2 * cm, 2.5 * cm, 2.5 * cm, 7.8 * cm],
    ))
    story.append(Paragraph(
        "Table 4 — Métriques bonus mesurées (pas estimées) sur le jeu de 20 questions.",
        s["caption"],
    ))
    story.append(Paragraph("6.1 Extrait du détail question par question (mode texte)", s["h2"]))
    story.append(table(
        [
            ["Qid", "Type", "Top5 ?", "Rang", "Top document"],
            ["Q01", "texte", "non", "10", "manuel_pompe_a"],
            ["Q02", "contradictoire", "oui", "5", "codes_alarme_pompe_a"],
            ["Q07", "ambigu", "oui", "3", "codes_alarme_comp_a"],
            ["Q09", "acces", "oui*", "—", "pas de note_service (OK ACL)"],
            ["Q12", "texte", "oui", "1", "fiche_securite_generale_pompes"],
            ["Q15", "photo", "non†", "—", "besoin mode multimodal"],
            ["Q18", "texte", "oui", "1", "historique_pompe_a"],
            ["Q19", "ambigu", "oui", "1", "codes_alarme_pompe_b"],
        ],
        col_widths=[1.6 * cm, 2.8 * cm, 1.8 * cm, 1.6 * cm, 9.2 * cm],
    ))
    story.append(Paragraph(
        "Table 5 — Échantillon. * succès ACL = absence du document interdit. "
        "† en mode texte seul, les questions photo échouent souvent — d'où le gain multimodal.",
        s["caption"],
    ))
    story.append(Paragraph("6.2 Analyse de trois échecs", s["h2"]))
    story.append(Paragraph(
        "<b>Échec A — Q01 texte.</b> Attendu codes_alarme_pompe_a p.2 ; obtenu manuel_pompe_a "
        "(rang 10). Le manuel évoque aussi E41 avec un seuil différent (85 °C, PIEGE-04). "
        "L'embedding dense favorise le document le plus long. "
        "<i>Correction prévue</i> : boost lexical des motifs E\\d\\d et/ou filtre type_document.",
        s["body"],
    ))
    story.append(Paragraph(
        "<b>Échec B — Q03 texte.</b> Attendu proc_vidange_pompe_a_v2 p.3 ; le bon document "
        "arrive en tête mais sur une autre page. Le critère d'évaluation page-stricte pénalise "
        "un succès documentaire réel. "
        "<i>Correction prévue</i> : métrique à deux niveaux (document puis page) ; densifier "
        "les chunks autour des couples N·m.",
        s["body"],
    ))
    story.append(Paragraph(
        "<b>Échec C — Q14/Q16 photo.</b> Les panneaux synthétiques se ressemblent (PIEGE-01). "
        "CLIP ramène parfois des figures de procédures. "
        "<i>Correction prévue</i> : indexation exhaustive des photos ; poursuivre le benchmark "
        "d'encodeurs CLIP ; éventuellement une description textuelle courte indexée en BGE-M3.",
        s["body"],
    ))
    story.append(PageBreak())

    # 7 Captures
    story.append(Paragraph("7. Captures d'écran de recherches", s["h1"]))
    story.append(Paragraph(
        "Les trois captures ci-dessous sont produites à partir du service de recherche réel "
        "(mêmes encodeurs et même index Qdrant que l'évaluation) et présentées dans le style "
        "de l'UI Streamlit livrée.",
        s["body"],
    ))
    story.append(Paragraph("7.1 Recherche texte — E41 / tech_pompes", s["h2"]))
    story.append(_img(CAPTURES / "recherche_texte.png", width=15.5 * cm))
    story.append(Paragraph("Figure 1 — recherche_texte.png", s["caption"]))
    story.append(Paragraph("7.2 Recherche avec photo — panneau compresseur A", s["h2"]))
    story.append(_img(CAPTURES / "recherche_photo.png", width=15.5 * cm))
    story.append(Paragraph("Figure 2 — recherche_photo.png", s["caption"]))
    story.append(PageBreak())
    story.append(Paragraph("7.3 Accès refusé — note de service / tech_pompes", s["h2"]))
    story.append(_img(CAPTURES / "acces_refuse.png", width=15.5 * cm))
    story.append(Paragraph("Figure 3 — acces_refuse.png", s["caption"]))
    story.append(Paragraph(
        "Dans ce scénario, le filtre ACL exclut note_service_compresseurs avant toute restitution. "
        "Les tests unitaires confirment l'invariant ; la capture documente le comportement UI.",
        s["body"],
    ))

    # 8
    story.append(Paragraph("8. Difficultés rencontrées et répartition du travail", s["h1"]))
    story.append(Paragraph("8.1 Difficultés", s["h2"]))
    story.append(Paragraph(
        "• <b>CPU only</b> — chargement et inférence BGE-M3 longs ; nécessité d'indexer en un "
        "seul process pour éviter de recharger le modèle à chaque document.<br/>"
        "• <b>Docker Desktop arrêté</b> par intermittence — bascule sur Qdrant embarqué "
        "(data/qdrant_l2) pour garantir la démo.<br/>"
        "• <b>Artefacts CLIP BPE</b> hérités d'une expérimentation notebook (E41 → « e 4 1 ») "
        "— corrigés pour l'index L2 via découpage caractère et payloads lisibles.<br/>"
        "• <b>Pièges du corpus</b> — volontaires et pédagogiques, ils baissent le Recall brut "
        "mais forcent une analyse honnête (objectif des consignes).",
        s["body"],
    ))
    story.append(Paragraph("8.2 Répartition", s["h2"]))
    story.append(table(
        [
            ["Membre", "Responsabilités principales L2"],
            ["ESSADIK", "Corpus, inventaire, validation des pièges, relecture rapport/veille"],
            ["FATTAH", "Ingestion, OCR, benchmark outils, indexation Qdrant BGE-M3/CLIP"],
            ["FATHALLAH", "Recherche RRF, ACL, API/Streamlit, évaluation, packaging Classroom"],
        ],
        col_widths=[3.5 * cm, 13.5 * cm],
    ))
    story.append(Paragraph("Table 6 — Répartition du travail.", s["caption"]))
    story.append(Paragraph(
        "La revue finale du rapport, de la veille et du ZIP Classroom a été collective. "
        "Le tag v0.2-L2 marque la version déposée.",
        s["body"],
    ))
    story.append(Spacer(1, 0.6 * cm))
    story.append(Paragraph(
        "— Fin du rapport (hors annexes CSV du dossier Resultats) —",
        s["caption"],
    ))

    doc.build(story, onFirstPage=footer, onLaterPages=footer)


def build_veille(path: Path) -> None:
    s = styles()
    doc = SimpleDocTemplate(
        str(path), pagesize=A4,
        leftMargin=2 * cm, rightMargin=2 * cm,
        topMargin=1.7 * cm, bottomMargin=1.7 * cm,
        title=f"L2_MaintiDoc_{NOM}_Veille", author=NOM,
    )
    story = []
    story.append(Spacer(1, 1.2 * cm))
    story.append(Paragraph("Veille — Bonnes pratiques RAG multimodal", s["cover"]))
    story.append(Paragraph(f"MaintiDoc · Équipe {NOM} · Livrable 2", s["subtitle"]))
    story.append(Paragraph("Période : 25–29 novembre 2026", s["subtitle"]))
    story.append(Spacer(1, 0.6 * cm))

    story.append(Paragraph("1. Méthode", s["h1"]))
    story.append(Paragraph(
        "L'équipe s'est posé quatre questions opérationnelles : (i) quelle granularité de "
        "découpage pour des manuels avec tableaux de codes ? (ii) comment faire cohabiter "
        "recherche textuelle et visuelle sans calibrage de scores ? (iii) où placer le "
        "contrôle d'accès pour qu'il soit non contournable ? (iv) quels encodeurs multilingues "
        "retenir pour le français industriel ?",
        s["body"],
    ))
    story.append(Paragraph(
        "Outils de veille : documentation officielle (Qdrant, OpenCLIP, Sentence-Transformers), "
        "arXiv, ACM DL. Un assistant IA a proposé des pistes de lecture ; "
        "<b>aucune source non ouverte et lue n'est comptée</b>. "
        "Les références sont recensées dans sources_veille.csv avec date de consultation et "
        "vérificateur (ESSADIK / FATTAH / FATHALLAH).",
        s["body"],
    ))

    story.append(Paragraph("2. Fiches thématiques", s["h1"]))

    story.append(Paragraph("Fiche A — Découpage des documents", s["h2"]))
    story.append(Paragraph(
        "<b>Problème résolu.</b> Un chunk trop long noie un code d'alarme ; trop court le sépare "
        "de son seuil. <b>Approches courantes.</b> Fenêtres à taille fixe avec chevauchement ; "
        "segmentation structurelle (titres, tableaux, figures) ; chunking sémantique [S6]. "
        "<b>Avantages / limites.</b> Le fixe est reproductible mais aveugle à la mise en page ; "
        "le structurel respecte les tableaux mais dépend de la qualité d'extraction PDF. "
        "<b>Retenu pour MaintiDoc.</b> Passages ~500 caractères, chevauchement 80, plus éléments "
        "tableau/figure séparés via PyMuPDF — choix appliqué dans scripts/ingest.py.",
        s["body"],
    ))

    story.append(Paragraph("Fiche B — Recherche multimodale", s["h2"]))
    story.append(Paragraph(
        "<b>Problème.</b> Une question en français doit retrouver à la fois un passage OCR et "
        "une photo de panneau. <b>Approches.</b> Encodeur joint texte-image (CLIP/OpenCLIP) "
        "[S3][S4] ; captioning puis index texte ; double index dense. "
        "<b>Limites.</b> CLIP aligne le visuel mais reste fragile sur le jargon (E41, couples N·m). "
        "Le captioning suppose un VLM (semaine 3). "
        "<b>Retenu.</b> BGE-M3 pour le texte technique [S2] et OpenCLIP pour les images, "
        "fusionnés ensuite — appliqué dans indexation/ et recherche/.",
        s["body"],
    ))

    story.append(Paragraph("Fiche C — Métadonnées et contrôle d'accès", s["h2"]))
    story.append(Paragraph(
        "<b>Problème.</b> Empêcher qu'un technicien pompes voie une note « responsables » même "
        "si l'embedding matche parfaitement. <b>Approches.</b> Filtre post-hoc ; filtre payload "
        "avant kNN ; index séparés par tenant [S1]. "
        "<b>Limites.</b> Le post-filtre laisse des documents interdits influencer le top-k. "
        "<b>Retenu.</b> groupes_acces dans le payload Qdrant + MatchAny avant query_points ; "
        "config utilisateurs.yaml — appliqué et testé (tests/test_acces.py).",
        s["body"],
    ))
    story.append(PageBreak())

    story.append(Paragraph("Fiche D — Fusion des résultats et évaluation", s["h2"]))
    story.append(Paragraph(
        "<b>Problème.</b> Fusionner des listes aux scores non commensurables (cosine BGE vs CLIP). "
        "<b>Approches.</b> Reciprocal Rank Fusion [S5] ; somme de scores normalisés ; "
        "learning-to-rank / reranker [S6]. "
        "<b>Avantages / limites.</b> RRF ignore l'échelle des scores et se contente des rangs : "
        "idéal quand texte et image ne sont pas calibrés. En contrepartie, un très bon score "
        "dense peut être dilué s'il arrive seulement en rang 3–4. Les rerankers cross-encoder "
        "corrigent cela mais coûtent cher en latence et sortent du périmètre L2. "
        "<b>Retenu.</b> RRF (k=60) en L2, simple et robuste. "
        "Évaluation courte à 20 questions avec Recall@5 et MRR@10 (bonus). "
        "Reranker et hybride BM25+dense : <b>reportés</b> en semaine 5.",
        s["body"],
    ))

    story.append(Paragraph(
        "Complément méthodologique pour MaintiDoc : le jeu d'évaluation L2 n'a pas vocation "
        "à remplacer l'évaluation complète de la semaine 5. Il sert à vérifier que la chaîne "
        "fonctionne de bout en bout et à comparer deux réglages (texte vs multimodal) dans "
        "des conditions identiques (mêmes questions, même machine, mêmes index). Les échecs "
        "analysés dans le rapport (E41 manuel vs codes, pages de procédure, panneaux proches) "
        "guident précisément les chantiers reportés : hybride lexical, métrique document/page, "
        "benchmark CLIP élargi.",
        s["body"],
    ))

    story.append(Paragraph("3. Tableau de synthèse", s["h1"]))
    story.append(table(
        [
            ["Bonne pratique", "Sources", "Décision", "Justification MaintiDoc"],
            ["Découper texte + tableaux + figures", "[S6]", "Appliquée", "elements.json typés"],
            ["Chevauchement anti-coupure codes", "[S6]", "Appliquée", "80 caractères"],
            ["Embeddings texte BGE-M3", "[S2]", "Appliquée", "FR + datasheets EN"],
            ["Encodeur OpenCLIP images", "[S3][S4]", "Appliquée", "Photos / schémas"],
            ["ACL payload avant kNN", "[S1]", "Appliquée", "groupes_acces"],
            ["Fusion RRF multi-listes", "[S5]", "Appliquée", "Texte + image + photo"],
            ["Hybride BM25 + dense", "[S5]", "Reportée", "Semaine 5"],
            ["Reranker cross-encoder", "[S6]", "Reportée", "Hors scope L2"],
            ["Captioning VLM des figures", "[S3]", "Écartée", "Génération = semaine 3"],
        ],
        col_widths=[4.6 * cm, 2.2 * cm, 2.5 * cm, 6.7 * cm],
    ))
    story.append(Paragraph(
        "Table V1 — Décisions (appliquée / reportée / écartée) et ancrage code.",
        s["caption"],
    ))

    story.append(Paragraph("4. Liste des sources", s["h1"]))
    story.append(Paragraph(
        "Exigences respectées : ≥5 sources, ≥2 primaires (articles / doc officielle), "
        "sources majoritairement ≥2023 sauf fondateurs CLIP (2021) et RRF (2009) justifiés "
        "comme textes de référence de l'encodeur multimodal et de la fusion par rangs.",
        s["body"],
    ))
    story.append(Paragraph(
        "[S1] Qdrant Documentation — Filtering and Payload. Documentation officielle, 2025. "
        "https://qdrant.tech/documentation/concepts/filtering/ — consulté 2026-11-29 (ESSADIK). "
        "Primary : doc outil.<br/><br/>"
        "[S2] Chen et al. — BGE M3-Embedding: Multi-Lingual, Multi-Functionality, "
        "Multi-Granularity Text Embeddings. arXiv:2402.03216, 2024 — consulté 2026-11-29 (FATTAH). "
        "Primary : article.<br/><br/>"
        "[S3] Radford et al. — Learning Transferable Visual Models From Natural Language "
        "Supervision (CLIP). arXiv:2103.00020, 2021 — texte fondateur justifié ; "
        "consulté 2026-11-29 (FATHALLAH). Primary : article fondateur.<br/><br/>"
        "[S4] mlfoundations — OpenCLIP (modèles et entraînement). Documentation / dépôt, 2024. "
        "https://github.com/mlfoundations/open_clip — consulté 2026-11-29 (ESSADIK).<br/><br/>"
        "[S5] Cormack, Clarke, Buettcher — Reciprocal Rank Fusion outperforms Condorcet and "
        "individual Rank Learning Methods. SIGIR 2009 — fondateur de la fusion par rangs ; "
        "consulté 2026-11-29 (FATTAH). Primary historique justifié.<br/><br/>"
        "[S6] UKPLab — Sentence-Transformers Documentation. 2025. https://www.sbert.net/ "
        "— consulté 2026-11-29 (FATHALLAH).",
        s["small"],
    ))
    story.append(Spacer(1, 0.4 * cm))
    story.append(Paragraph(
        "Inventaire machine-lisible : docs/veille/sources_veille.csv (copie dans Resultats/). "
        "Chaque URL a été ouverte ; les entrées non vérifiables auraient été retirées du décompte.",
        s["caption"],
    ))
    story.append(Paragraph(
        "Cette veille ne résume pas la littérature : elle justifie les choix techniques "
        "concrets du livrable 2 MaintiDoc et indique explicitement ce qui est reporté ou écarté.",
        s["body"],
    ))

    doc.build(story, onFirstPage=footer, onLaterPages=footer)


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    rapport = OUT / f"L2_MaintiDoc_{NOM}_Rapport.pdf"
    veille = OUT / f"L2_MaintiDoc_{NOM}_Veille.pdf"
    build_rapport(rapport)
    build_veille(veille)
    import pymupdf
    for p in (rapport, veille):
        with pymupdf.open(p) as pdf:
            print(f"{p} → {len(pdf)} pages")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
