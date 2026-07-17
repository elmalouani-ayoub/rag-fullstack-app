"""Service RAG : encapsule le pipeline `ragkit` du Projet 1 en un singleton.

Le pipeline (chunking + embeddings + index) est construit UNE SEULE FOIS au demarrage
de l'application, puis reutilise pour chaque requete. C'est ce qui permet a l'API de
repondre rapidement.
"""
from __future__ import annotations

from functools import lru_cache

from ragkit.config import RunConfig
from ragkit.llm import get_llm
from ragkit.loaders import load_corpus
from ragkit.pipeline import RagPipeline

from .config import settings
from .schemas import AskResponse, Source


class RagService:
    def __init__(self) -> None:
        docs = load_corpus(settings.corpus_dir)
        self.n_documents = len(docs)
        config = RunConfig(
            chunk_size=settings.chunk_size,
            chunk_overlap=settings.chunk_overlap,
            top_k=settings.top_k,
            embedding=settings.embedding,
        )
        llm = (
            get_llm("ollama", model=settings.ollama_model)
            if settings.llm == "ollama"
            else get_llm("extractive")
        )
        self.pipeline = RagPipeline(docs, config, llm=llm)

    def ask(self, question: str) -> AskResponse:
        result = self.pipeline.answer(question)
        answer = _clean_answer(result.answer)
        sources = [
            Source(
                doc=r.chunk.doc_id,
                chunk_id=r.chunk.chunk_id,
                score=round(r.score, 4),
                snippet=_snippet(r.chunk.text),
            )
            for r in result.retrieved
        ]
        return AskResponse(question=question, answer=answer, sources=sources)


def _snippet(text: str, max_chars: int = 240) -> str:
    import re

    text = re.sub(r"[#*`]", " ", text)          # retire le markdown
    text = re.sub(r"\s+([.,;:])", r"\1", text)   # espaces avant ponctuation
    text = " ".join(text.split())
    return text if len(text) <= max_chars else text[:max_chars].rstrip() + "..."


def _clean_answer(text: str) -> str:
    """Retire un eventuel titre de document en tete et les espaces parasites."""
    import re

    # retire "Titre du document — Groupe Meridian " s'il apparait en debut
    text = re.sub(r"^.*?—\s*Groupe Meridian\s*", "", text)
    # espaces avant ponctuation laisses par le nettoyage markdown
    text = re.sub(r"\s+([.,;:])", r"\1", text)
    return " ".join(text.split()).strip()


@lru_cache(maxsize=1)
def get_service() -> RagService:
    """Singleton : construit le pipeline au premier appel, le reutilise ensuite."""
    return RagService()
