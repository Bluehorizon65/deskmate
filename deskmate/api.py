"""Web app and API.   uvicorn deskmate.api:create_app --factory"""
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from . import search
from .assist import assist
from .knowledge import ARTICLES

STATIC = Path(__file__).parent / "static"


class Message(BaseModel):
    message: str = Field(min_length=1, max_length=1000)


def create_app() -> FastAPI:
    app = FastAPI(title="Deskmate", description="Suggested, sourced replies for support agents", docs_url="/api/docs")
    index = search.Index()
    cutoffs = {m: search.choose_cutoff(index, m) for m in search.MODES}
    results = [search.evaluate(index, m, cutoffs[m]) for m in search.MODES]

    @app.get("/healthz")
    def healthz():
        return {"ok": True}

    @app.post("/api/assist")
    def suggest(m: Message):
        return assist(index, cutoffs["both"], m.message)

    @app.get("/api/quality")
    def quality():
        return results

    @app.get("/api/articles")
    def articles():
        return [{"id": i, "title": t, "text": x} for i, t, x, _, _ in ARTICLES]

    app.mount("/static", StaticFiles(directory=STATIC), name="static")

    @app.get("/")
    def home():
        return FileResponse(STATIC / "index.html")

    return app
