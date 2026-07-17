"""Configuration du service, pilotee par variables d'environnement.

Par defaut, l'app tourne 100 % hors-ligne (embeddings tfidf + LLM extractif) : elle
demarre sans aucun modele a telecharger ni serveur externe. On peut basculer vers
Ollama (Mistral/Llama 3 + embeddings semantiques) via les variables d'environnement.

La configuration RAG par defaut reprend la MEILLEURE configuration trouvee lors du
tuning du Projet 1 (chunk_size=80, overlap=40), avec top_k=3 pour afficher plusieurs
sources dans l'interface.
"""
from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass
class Settings:
    # RAG
    embedding: str = os.getenv("RAG_EMBEDDING", "tfidf")   # tfidf | hashing | sentence-transformers | ollama
    llm: str = os.getenv("RAG_LLM", "extractive")           # extractive | ollama
    ollama_model: str = os.getenv("RAG_OLLAMA_MODEL", "mistral")
    chunk_size: int = int(os.getenv("RAG_CHUNK_SIZE", "80"))
    chunk_overlap: int = int(os.getenv("RAG_CHUNK_OVERLAP", "40"))
    top_k: int = int(os.getenv("RAG_TOP_K", "3"))

    # Chemins
    corpus_dir: str = os.getenv("RAG_CORPUS_DIR", "data/corpus")

    # API
    cors_origins: str = os.getenv("CORS_ORIGINS", "*")


settings = Settings()
