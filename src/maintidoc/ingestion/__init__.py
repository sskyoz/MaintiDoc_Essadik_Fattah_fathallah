"""Ingestion L2 : extraction, OCR, découpage, métadonnées inventaire."""

from maintidoc.ingestion.pipeline import ingerer_corpus, ingerer_document

__all__ = ["ingerer_corpus", "ingerer_document"]
