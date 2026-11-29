"""Page Streamlit de test de la recherche multimodale."""

from __future__ import annotations

import streamlit as st

from maintidoc.acces.utilisateurs import charger_utilisateurs
from maintidoc.recherche.service import rechercher


def main() -> None:
    st.set_page_config(page_title="MaintiDoc L2 — Recherche", layout="wide")
    st.title("MaintiDoc — recherche multimodale (L2)")
    users = charger_utilisateurs()
    utilisateur = st.selectbox("Utilisateur", list(users.keys()))
    question = st.text_input("Question", "Que signifie E41 ?")
    mode = st.radio("Mode", ["multimodal", "texte"], horizontal=True)
    photo = st.file_uploader("Photo (optionnel)", type=["jpg", "jpeg", "png"])
    if st.button("Rechercher"):
        chemin = None
        if photo is not None:
            tmp = st.session_state.get("_photo_path")
            from pathlib import Path

            cible = Path("data/_tmp_upload") / photo.name
            cible.parent.mkdir(parents=True, exist_ok=True)
            cible.write_bytes(photo.getvalue())
            chemin = cible
        try:
            hits = rechercher(
                question,
                utilisateur=utilisateur,
                photo=chemin,
                mode=mode,  # type: ignore[arg-type]
                k=5,
            )
        except Exception as exc:  # noqa: BLE001
            st.error(str(exc))
            return
        if not hits:
            st.warning("Aucun résultat (accès insuffisant ou index vide).")
            return
        for hit in hits:
            with st.container():
                st.markdown(
                    f"**#{hit.get('rang')}** `{hit.get('document_id')}` "
                    f"p.{hit.get('page')} — {hit.get('type_element')} "
                    f"(score RRF={hit.get('score_rrf', 0):.4f})"
                )
                st.write(hit.get("texte", "")[:500])
                img = hit.get("chemin_image")
                if img:
                    try:
                        st.image(img, width=240)
                    except Exception:  # noqa: BLE001
                        pass


if __name__ == "__main__":
    main()
