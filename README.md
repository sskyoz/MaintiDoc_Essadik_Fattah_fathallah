# MaintiDoc — Livrable 2 (RAG multimodal)

Assistant documentaire multimodal pour la maintenance.  
Équipe : **ESSADIK-FATTAH-FATHALLAH** · tag cible : `v0.2-L2`

## Modèles

| Rôle | Modèle | Version / poids |
|------|--------|-----------------|
| Texte | BGE-M3 (`BAAI/bge-m3`) | Sentence-Transformers 6.3 |
| Images | OpenCLIP ViT-B-32 | `laion2b_s34b_b79k` |
| OCR (scans) | RapidOCR (défaut) | vs Tesseract 5.4 (benchmark) |

Index Qdrant embarqué : `data/qdrant_l2/` (ou `MAINTIDOC_QDRANT_URL` + `docker compose up -d qdrant`).

## Installation

```bash
python -m venv .venv
.\.venv\Scripts\activate          # Windows
pip install -r requirements.txt
pip install -e .
cp .env.example .env              # sans secrets
```

Services optionnels : `docker compose up -d qdrant postgres rustfs`

## Ingestion

```bash
python scripts/ingest.py --corpus corpus/
python scripts/benchmark_ocr.py --corpus corpus/ --out eval/benchmark_outils.csv
```

Découpage : passages ~500 car. / chevauchement 80 + tableaux + figures ; métadonnées depuis `corpus/inventaire.csv`.

## Indexation

```bash
python scripts/indexer.py --document codes_alarme_pompe_a
python scripts/indexer.py --tout
```

## Recherche

```bash
# API
uvicorn maintidoc.recherche.api:app --host 127.0.0.1 --port 8000

# UI
streamlit run src/maintidoc/recherche/ui_streamlit.py
```

Exemple API :

```bash
curl -X POST http://127.0.0.1:8000/search -H "Content-Type: application/json" ^
  -d "{\"question\":\"Que signifie E41 ?\",\"utilisateur\":\"tech_pompes\",\"mode\":\"multimodal\",\"k\":5}"
```

ACL : `config/utilisateurs.yaml` — filtre **avant** Qdrant.

## Évaluation

```bash
python scripts/evaluer_recherche.py --questions eval/questions_test.csv --out eval/resultats_evaluation.csv
pytest tests/test_acces.py -q
```

## Structure L2

```
src/maintidoc/{ingestion,indexation,recherche,acces}/
scripts/{ingest,indexer,evaluer_recherche,benchmark_ocr}.py
config/utilisateurs.yaml
eval/{questions_test,benchmark_outils}.csv
docs/veille/
corpus/
```
