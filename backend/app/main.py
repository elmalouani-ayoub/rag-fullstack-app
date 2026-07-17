"""API FastAPI exposant le systeme RAG du Projet 1.

Routes :
  - GET  /health   -> etat du service et configuration active
  - POST /ask      -> pose une question, renvoie la reponse + les sources
  - GET  /docs     -> documentation interactive (Swagger UI, fournie par FastAPI)

L'app charge le pipeline au demarrage (lifespan) pour que la premiere requete soit
deja rapide.
"""
from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .rag_service import get_service
from .schemas import AskRequest, AskResponse, HealthResponse


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Precharge le pipeline RAG au demarrage (build de l'index une seule fois)
    get_service()
    yield


app = FastAPI(
    title="RAG Assistant API",
    description="Assistant de questions-reponses sur une base de connaissances metier, "
                "propulse par le systeme RAG du Projet 1.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in settings.cors_origins.split(",")],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", response_model=HealthResponse, tags=["meta"])
def health() -> HealthResponse:
    svc = get_service()
    return HealthResponse(
        status="ok",
        embedding=settings.embedding,
        llm=settings.llm,
        n_documents=svc.n_documents,
        top_k=settings.top_k,
    )


@app.post("/ask", response_model=AskResponse, tags=["rag"])
def ask(req: AskRequest) -> AskResponse:
    """Pose une question au RAG et renvoie la reponse accompagnee de ses sources."""
    return get_service().ask(req.question)
