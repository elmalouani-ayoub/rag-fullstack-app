"""Schemas d'entree/sortie de l'API (Pydantic)."""
from __future__ import annotations

from pydantic import BaseModel, Field


class AskRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=500,
                          examples=["Combien de jours de teletravail par semaine ?"])


class Source(BaseModel):
    doc: str = Field(..., description="Document source (nom de fichier)")
    chunk_id: str
    score: float = Field(..., description="Similarite cosinus avec la question")
    snippet: str = Field(..., description="Extrait du chunk recupere")


class AskResponse(BaseModel):
    question: str
    answer: str
    sources: list[Source]


class HealthResponse(BaseModel):
    status: str
    embedding: str
    llm: str
    n_documents: int
    top_k: int
