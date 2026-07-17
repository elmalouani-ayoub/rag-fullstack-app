"""Tests de l'API (TestClient, sans serveur ni modele externe)."""
import sys
from pathlib import Path

# rendre 'app' et 'ragkit' importables + se placer sur le corpus
BACKEND = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND))
import os
os.chdir(BACKEND)

from fastapi.testclient import TestClient  # noqa: E402
from app.main import app  # noqa: E402

client = TestClient(app)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert body["n_documents"] == 10


def test_ask_returns_answer_and_sources():
    r = client.post("/ask", json={"question": "Combien de jours de teletravail par semaine ?"})
    assert r.status_code == 200
    body = r.json()
    assert body["question"]
    assert len(body["answer"]) > 0
    assert len(body["sources"]) == 3
    # le bon document doit figurer parmi les sources
    assert any("teletravail" in s["doc"] for s in body["sources"])
    # chaque source expose un score et un extrait
    for s in body["sources"]:
        assert "score" in s and "snippet" in s


def test_ask_validates_empty_question():
    r = client.post("/ask", json={"question": ""})
    assert r.status_code == 422  # validation Pydantic
