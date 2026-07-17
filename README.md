# RAG Assistant — application full stack (Vue.js + FastAPI)

![Vue](https://img.shields.io/badge/frontend-Vue%203%20%2B%20Vite-42b883)
![FastAPI](https://img.shields.io/badge/backend-FastAPI-009688)
![Docker](https://img.shields.io/badge/deploy-Docker%20Compose-2496ed)
![License](https://img.shields.io/badge/license-MIT-green)

Une **application web full stack** qui expose un assistant de questions-réponses sur une
base de connaissances métier. Le front (Vue 3) dialogue avec une API REST (FastAPI) qui
s'appuie sur le **système RAG du [Projet 1](../rag-eval-tuning)** comme back-end intelligent.

> **L'angle du projet :** faire le pont entre data/IA et développement web. Le RAG n'est
> pas une boîte noire branchée à un chatbot — chaque réponse **cite les documents** sur
> lesquels elle s'appuie, avec leur score de pertinence.

![Démo](docs/demo.gif)

## Aperçu

| Question posée, réponse sourcée | Fil de conversation |
|---|---|
| ![Réponse](docs/screenshot.png) | ![Conversation](docs/screenshot-conversation.png) |

## Ce que fait l'application

- **Interface de chat** (Vue 3) : on pose une question en langage naturel, on obtient une
  réponse et **la liste des documents sources** avec leur score de similarité.
- **API REST** (FastAPI) : route `/ask` qui prend une question et renvoie `{réponse, sources}`,
  plus `/health` et une doc interactive Swagger sur `/docs`.
- **Back-end RAG réutilisé du Projet 1** : le package `ragkit` (chunking, embeddings, index
  vectoriel, retrieval) est branché tel quel derrière l'API.
- **Fonctionne 100 % hors-ligne** par défaut (embeddings TF-IDF + réponse extractive) :
  aucune clé, aucun modèle à télécharger — un recruteur peut lancer l'app en une commande.
- **Chemin production branché** : bascule vers **Ollama** (Mistral / Llama 3 + embeddings
  sémantiques) via variables d'environnement.

## Architecture

```mermaid
flowchart LR
    U[Utilisateur] --> FE[Front Vue 3 + Vite<br/>chat + affichage des sources]
    FE -- POST /ask --> API[API FastAPI<br/>/ask · /health · /docs]
    API --> SVC[RagService<br/>singleton]
    SVC --> RK[ragkit — Projet 1<br/>chunking · embeddings · retrieval]
    RK --> C[(Corpus<br/>base de connaissances)]
    RK -- réponse + sources --> API --> FE
```

En développement, Vite proxifie `/ask` et `/health` vers le backend. En production,
`docker-compose` lance nginx (front) + FastAPI (back), nginx assurant le même proxy.

## Démarrage rapide

### Option A — Docker (une commande)

```bash
docker compose up --build
# front : http://localhost:8080
# API   : http://localhost:8000/docs
```

### Option B — En local (dev)

```bash
# 1. Backend
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload            # http://localhost:8000

# 2. Frontend (dans un autre terminal)
cd frontend
npm install
npm run dev                              # http://localhost:5173
```

## API

**`POST /ask`**

```json
// requête
{ "question": "Quel est le préavis de démission pour un cadre ?" }

// réponse
{
  "question": "Quel est le préavis de démission pour un cadre ?",
  "answer": "En cas de démission, le salarié respecte un préavis de 3 mois pour un cadre...",
  "sources": [
    { "doc": "10-offboarding.md", "chunk_id": "10-offboarding.md#0",
      "score": 0.48, "snippet": "Préavis. En cas de démission..." }
  ]
}
```

**`GET /health`** → état du service et configuration active (embedding, LLM, nb de documents).

Documentation interactive auto-générée : `http://localhost:8000/docs`.

## Passer à un vrai LLM local (Ollama)

```bash
ollama pull mistral
ollama pull nomic-embed-text

cd backend && pip install requests
RAG_LLM=ollama RAG_EMBEDDING=ollama RAG_OLLAMA_MODEL=mistral \
    uvicorn app.main:app --reload
```

(ou via les variables d'environnement du service `backend` dans `docker-compose.yml`.)

## Structure du dépôt

```
rag-fullstack-app/
├── docker-compose.yml         # lance front + back en une commande
├── backend/
│   ├── app/
│   │   ├── main.py            # API FastAPI (routes, CORS, lifespan)
│   │   ├── schemas.py         # modèles Pydantic (requête/réponse)
│   │   ├── rag_service.py     # branche ragkit derrière l'API (singleton)
│   │   └── config.py          # configuration par variables d'environnement
│   ├── ragkit/               # ⭐ back-end RAG réutilisé du Projet 1
│   ├── data/corpus/          # base de connaissances (10 documents)
│   ├── tests/test_api.py     # tests d'API (TestClient)
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── App.vue           # écran principal (chat)
│   │   ├── components/
│   │   │   ├── ChatMessage.vue
│   │   │   └── SourceList.vue # ⭐ affichage des sources (élément signature)
│   │   ├── api.js            # client API
│   │   └── styles.css        # système de design
│   ├── vite.config.js        # proxy dev vers le backend
│   ├── nginx.conf            # proxy prod
│   └── Dockerfile
└── docs/                      # captures + GIF de démo
```

## Choix de conception

- **Réutilisation du Projet 1** : `ragkit` est intégré tel quel — l'app est la *couche web*
  au-dessus d'un moteur RAG déjà évalué et optimisé.
- **Les sources comme élément central** : l'UI met en avant la provenance (documents +
  scores), traitée comme des notes de bas de page numérotées. C'est ce qui distingue un
  RAG d'un simple chatbot.
- **Singleton de service** : l'index vectoriel est construit une seule fois au démarrage
  (lifespan FastAPI), pas à chaque requête.
- **Configuration par environnement** : passer de la démo hors-ligne au LLM local sans
  toucher au code.
- **Sépération front/back propre** : proxy en dev (Vite) et en prod (nginx), CORS gérés.

## Tests

```bash
cd backend && pip install -r requirements.txt httpx pytest
pytest -q          # teste /health, /ask et la validation des entrées
```

## Limites (honnêteté)

Projet d'**apprentissage**. Pas d'authentification, pas de persistance des conversations,
corpus réduit. La réponse par défaut est *extractive* (le vrai confort de génération vient
d'Ollama). Objectif assumé : montrer la capacité à livrer une **application full stack
fonctionnelle qui intègre un composant IA**.

## Stack

Vue 3 · Vite · FastAPI · Pydantic · Docker / nginx · (optionnel) Ollama · le package
`ragkit` du Projet 1.

---

*Licence MIT.*
