"""Recherche multimodale L2 (texte, visuelle, photo, RRF)."""

from maintidoc.recherche.rrf import fusion_rrf
from maintidoc.recherche.service import rechercher

__all__ = ["fusion_rrf", "rechercher"]
