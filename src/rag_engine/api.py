from pathlib import Path

import psycopg
import requests

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field

from rag_engine.generation.pipeline import answer_question
from rag_engine.generation.schemas import AnswerResponse


app = FastAPI(
    title="ActLens AI",
    description="Evaluated Hybrid RAG and Grounding Engine",
    version="0.1.0"
)


WEB_DIR = Path(__file__).resolve().parent / "web"

app.mount("/static", StaticFiles(directory=WEB_DIR), name="static")


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(WEB_DIR / "index.html")


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


class AskRequest(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        strict=True,
        str_strip_whitespace=True
    )

    query: str = Field(min_length=1, max_length=500)


@app.post("/ask", response_model=AnswerResponse)
def ask(request: AskRequest) -> AnswerResponse:
    try:
        result = answer_question(request.query)
    except (psycopg.OperationalError, requests.RequestException) as exc:
        raise HTTPException(
            status_code=503,
            detail="A required backend service is unavailable."
        ) from exc

    return AnswerResponse.model_validate(result)