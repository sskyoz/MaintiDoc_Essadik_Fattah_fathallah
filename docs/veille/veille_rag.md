# Veille RAG multimodal — MaintiDoc (Livrable 2)

## 1. Méthode

Questions posées : quelle taille de passage pour des manuels techniques ? comment fusionner texte et images ? où filtrer les ACL ? quels encodeurs multilingues pour le français ?

Outils : documentation officielle Qdrant / OpenCLIP / Sentence-Transformers, arXiv, assistant IA pour repérer des pistes puis lecture manuelle des sources.

Période : 25–29 novembre 2026.

## 2. Fiches thématiques

### Fiche A — Découpage des documents

**Problème.** Des passages trop longs diluent le signal ; trop courts cassent les codes d’alarme (E41) et les tableaux.

**Approches courantes.** Fenêtres à taille fixe avec chevauchement ; découpage structurel (titres, tableaux, figures) ; chunking sémantique.

**Avantages / limites.** Le fixe est simple et reproductible mais ignore la mise en page. Le structurel respecte tableaux/figures mais dépend de l’extracteur PDF.

**Retenu pour MaintiDoc.** Passages ~500 caractères / chevauchement 80, plus éléments `tableau` et `figure` séparés via PyMuPDF (`find_tables`, images). Justification : corpus riche en tableaux de codes et schémas [S6].

### Fiche B — Recherche multimodale

**Problème.** Une question en français doit retrouver à la fois un passage OCR et une photo de panneau.

**Approches.** Encodeur texte-image (CLIP/OpenCLIP) ; captioning puis index texte ; double index (texte dense + image).

**Avantages / limites.** CLIP aligne directement texte↔image [S3][S4] mais est faible sur le jargon technique. Le double index (BGE-M3 + CLIP) sépare les forces [S2].

**Retenu.** Index texte BGE-M3 et index image OpenCLIP ViT-B-32 (LAION), fusion RRF — pas de reranker en L2.

### Fiche C — Métadonnées et contrôle d’accès

**Problème.** Un technicien pompes ne doit jamais voir une note « responsables », même si l’embedding matche.

**Approches.** Filtre post-recherche ; filtre payload avant kNN ; index séparés par tenant.

**Avantages / limites.** Le post-filtre fuit des documents interdits dans le top-k interne. Le filtre payload Qdrant s’applique avant restitution [S1].

**Retenu.** `groupes_acces` dans le payload Qdrant + `MatchAny` avant `query_points` ; config `utilisateurs.yaml`.

### Fiche D — Fusion et évaluation

**Problème.** Combiner listes texte / image / photo sans calibrer les scores.

**Approches.** RRF [S5] ; somme de scores normalisés ; learning-to-rank.

**Retenu.** RRF (k=60) pour L2 ; jeu de 20 questions avec Recall@5 / MRR@10 en bonus. Reranking reporté semaine 5.

## 3. Tableau de synthèse

| Bonne pratique | Sources | Décision | Justification MaintiDoc |
| --- | --- | --- | --- |
| Découper texte + tableaux + figures | [S6] | Appliquée | `elements.json` typés |
| Chevauchement anti-coupure codes | [S6] | Appliquée | 80 car. |
| Embeddings texte multilingues BGE-M3 | [S2] | Appliquée | Français + anglais datasheets |
| Encodeur CLIP multilingue OpenCLIP | [S3][S4] | Appliquée | Photos de panneaux |
| Filtrage ACL dans Qdrant avant kNN | [S1] | Appliquée | `groupes_acces` |
| Fusion RRF multi-listes | [S5] | Appliquée | Texte + image + photo |
| Recherche hybride BM25+dense | [S5] | Reportée | Semaine 5 |
| Reranker cross-encoder | [S6] | Reportée | Hors scope L2 |
| Captioning VLM des figures | [S3] | Écartée | Génération = semaine 3 |

## 4. Sources

Voir `sources_veille.csv` ([S1]–[S6]). CLIP 2021 conservé comme texte fondateur de l’encodeur texte-image.
