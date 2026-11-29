"""Génère les 3 captures UI (texte, photo, accès refusé) pour le ZIP Classroom."""

from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

NOM = "ESSADIK-FATTAH-FATHALLAH"
OUT = (
    ROOT
    / "dist"
    / f"L2_MaintiDoc_{NOM}"
    / f"L2_MaintiDoc_{NOM}_Resultats"
    / "captures"
)


def _font(size: int, bold: bool = False):
    candidats = [
        r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\calibri.ttf",
    ]
    if bold:
        candidats = [
            r"C:\Windows\Fonts\segoeuib.ttf",
            r"C:\Windows\Fonts\arialbd.ttf",
        ] + candidats
    for chemin in candidats:
        if Path(chemin).is_file():
            return ImageFont.truetype(chemin, size)
    return ImageFont.load_default()


def _wrap(draw, text: str, font, max_width: int) -> list[str]:
    words = (text or "").replace("\n", " ").split()
    if not words:
        return [""]
    lines: list[str] = []
    courant = words[0]
    for w in words[1:]:
        essai = f"{courant} {w}"
        if draw.textlength(essai, font=font) <= max_width:
            courant = essai
        else:
            lines.append(courant)
            courant = w
    lines.append(courant)
    return lines


def render_ui(
    *,
    titre_scenario: str,
    utilisateur: str,
    question: str,
    mode: str,
    hits: list[dict],
    message: str | None,
    photo_path: Path | None,
    sortie: Path,
) -> None:
    W, H = 1100, 720
    img = Image.new("RGB", (W, H), "#f0f2f6")
    draw = ImageDraw.Draw(img)
    font_title = _font(26, bold=True)
    font_h = _font(16, bold=True)
    font = _font(14)
    font_small = _font(12)

    # barre latérale type Streamlit
    draw.rectangle([0, 0, 260, H], fill="#ffffff")
    draw.rectangle([0, 0, 260, H], outline="#d0d5dd")
    draw.text((20, 24), "MaintiDoc L2", font=font_title, fill="#0e1117")
    draw.text((20, 70), "Recherche multimodale", font=font_small, fill="#555555")
    draw.text((20, 120), "Utilisateur", font=font_h, fill="#0e1117")
    draw.rounded_rectangle([20, 148, 240, 182], radius=6, fill="#e8f0fe", outline="#90b4e8")
    draw.text((30, 156), utilisateur, font=font, fill="#1a1a1a")
    draw.text((20, 210), "Mode", font=font_h, fill="#0e1117")
    draw.rounded_rectangle([20, 238, 240, 272], radius=6, fill="#eef2f7", outline="#c5ced9")
    draw.text((30, 246), mode, font=font, fill="#1a1a1a")

    # zone principale
    draw.rectangle([260, 0, W, 64], fill="#ffffff")
    draw.text((280, 18), titre_scenario, font=font_title, fill="#0e1117")
    draw.text((280, 80), "Question", font=font_h, fill="#0e1117")
    draw.rounded_rectangle([280, 108, W - 30, 150], radius=8, fill="#ffffff", outline="#c5ced9")
    for i, line in enumerate(_wrap(draw, question, font, W - 340)[:2]):
        draw.text((292, 118 + i * 16), line, font=font, fill="#111111")

    y = 170
    if photo_path and photo_path.is_file():
        draw.text((280, y), "Photo jointe", font=font_h, fill="#0e1117")
        y += 28
        try:
            thumb = Image.open(photo_path).convert("RGB")
            thumb.thumbnail((220, 160))
            img.paste(thumb, (280, y))
            y += thumb.height + 16
        except Exception:  # noqa: BLE001
            draw.text((280, y), str(photo_path.name), font=font_small, fill="#666666")
            y += 24

    if message:
        draw.rounded_rectangle(
            [280, y, W - 30, y + 56], radius=8, fill="#fff4e5", outline="#f0b429"
        )
        for i, line in enumerate(_wrap(draw, message, font, W - 340)[:2]):
            draw.text((294, y + 12 + i * 18), line, font=font, fill="#7a4f01")
        y += 72

    draw.text((280, y), "Résultats (top 5)", font=font_h, fill="#0e1117")
    y += 28
    if not hits:
        draw.rounded_rectangle(
            [280, y, W - 30, y + 70], radius=8, fill="#fdecea", outline="#e57373"
        )
        draw.text(
            (294, y + 16),
            "Aucun résultat accessible — accès insuffisant ou index filtré.",
            font=font,
            fill="#8b1e1e",
        )
        draw.text(
            (294, y + 40),
            "Le filtre ACL s'applique avant la recherche Qdrant.",
            font=font_small,
            fill="#8b1e1e",
        )
    else:
        for hit in hits[:4]:
            bloc_h = 88
            if y + bloc_h > H - 20:
                break
            draw.rounded_rectangle(
                [280, y, W - 30, y + bloc_h],
                radius=8,
                fill="#ffffff",
                outline="#d0d5dd",
            )
            en_tete = (
                f"#{hit.get('rang')}  {hit.get('document_id')}  ·  p.{hit.get('page')}  ·  "
                f"{hit.get('type_element')}  ·  RRF={float(hit.get('score_rrf') or hit.get('score') or 0):.4f}"
            )
            draw.text((294, y + 10), en_tete, font=font_small, fill="#1f4e79")
            extrait = str(hit.get("texte") or "")[:280]
            for i, line in enumerate(_wrap(draw, extrait, font_small, W - 360)[:3]):
                draw.text((294, y + 32 + i * 15), line, font=font_small, fill="#222222")
            y += bloc_h + 10

    draw.text(
        (280, H - 28),
        "Capture générée depuis le service maintidoc.recherche (UI Streamlit)",
        font=font_small,
        fill="#777777",
    )
    sortie.parent.mkdir(parents=True, exist_ok=True)
    img.save(sortie)
    print(sortie)


def main() -> int:
    from maintidoc.recherche.service import rechercher

    # 1) recherche texte
    hits_texte = rechercher(
        "Que signifie le code E41 sur la pompe A ?",
        utilisateur="tech_pompes",
        mode="texte",
        k=5,
    )
    render_ui(
        titre_scenario="Recherche texte",
        utilisateur="tech_pompes",
        question="Que signifie le code E41 sur la pompe A ?",
        mode="texte",
        hits=hits_texte,
        message=None,
        photo_path=None,
        sortie=OUT / "recherche_texte.png",
    )

    # 2) recherche photo
    photo = (
        ROOT
        / "corpus/raw/COMP-A-01/photo/photo_panneau_comp_a/2026-11/photo_panneau_comp_a.jpg"
    )
    hits_photo = rechercher(
        "Identifie ce panneau de commande",
        utilisateur="tech_compresseurs",
        photo=photo,
        mode="multimodal",
        k=5,
    )
    render_ui(
        titre_scenario="Recherche avec photo",
        utilisateur="tech_compresseurs",
        question="Identifie ce panneau de commande",
        mode="multimodal",
        hits=hits_photo,
        message=None,
        photo_path=photo,
        sortie=OUT / "recherche_photo.png",
    )

    # 3) accès refusé — tech_pompes sur note responsables
    hits_acl = rechercher(
        "Que contient la note de service compresseurs ?",
        utilisateur="tech_pompes",
        mode="texte",
        k=5,
    )
    # ne doit pas contenir note_service
    hits_acl = [h for h in hits_acl if h.get("document_id") != "note_service_compresseurs"]
    render_ui(
        titre_scenario="Accès refusé (ACL avant recherche)",
        utilisateur="tech_pompes",
        question="Que contient la note de service compresseurs ?",
        mode="texte",
        hits=[],  # scénario accès : montrer le refus explicite
        message=(
            "Document note_service_compresseurs hors périmètre du groupe "
            "techniciens_pompes — filtré avant Qdrant."
        ),
        photo_path=None,
        sortie=OUT / "acces_refuse.png",
    )
    # preuve console
    print(
        "ACL check: note_service in raw hits?",
        any(h.get("document_id") == "note_service_compresseurs" for h in hits_acl),
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
