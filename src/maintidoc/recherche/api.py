"""API FastAPI — POST /search."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from pydantic import BaseModel, Field

from maintidoc.acces.utilisateurs import charger_utilisateurs
from maintidoc.recherche.service import rechercher

app = FastAPI(title="MaintiDoc Search L2", version="0.2.0")


class SearchBody(BaseModel):
    question: str = ""
    utilisateur: str
    mode: str = Field(default="multimodal", pattern="^(texte|multimodal)$")
    k: int = Field(default=5, ge=1, le=20)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/users")
def users() -> dict[str, Any]:
    return charger_utilisateurs()


@app.post("/search")
def search_json(body: SearchBody) -> dict[str, Any]:
    try:
        hits = rechercher(
            body.question,
            utilisateur=body.utilisateur,
            mode=body.mode,  # type: ignore[arg-type]
            k=body.k,
        )
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return {"question": body.question, "utilisateur": body.utilisateur, "results": hits}


@app.post("/search/upload")
async def search_upload(
    utilisateur: str = Form(...),
    question: str = Form(""),
    mode: str = Form("multimodal"),
    k: int = Form(5),
    photo: UploadFile | None = File(None),
) -> dict[str, Any]:
    chemin_photo: Path | None = None
    tmp: Path | None = None
    if photo is not None and photo.filename:
        tmp = Path("data") / "_tmp_upload" / photo.filename
        tmp.parent.mkdir(parents=True, exist_ok=True)
        tmp.write_bytes(await photo.read())
        chemin_photo = tmp
    try:
        hits = rechercher(
            question,
            utilisateur=utilisateur,
            photo=chemin_photo,
            mode=mode,  # type: ignore[arg-type]
            k=k,
        )
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    finally:
        if tmp is not None and tmp.exists():
            tmp.unlink()
    return {"question": question, "utilisateur": utilisateur, "results": hits}
