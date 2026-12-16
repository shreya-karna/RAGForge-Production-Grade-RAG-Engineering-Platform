# RAGForge — RAG Engineering Workbench

An inspectable end-to-end Retrieval-Augmented Generation (RAG) product: document ingestion, chunking, hybrid retrieval, reranking, grounded answers with citations, and retrieval evaluation.

> **Transparent baseline:** out of the box, RAGForge runs offline with deterministic lexical feature hashing + BM25 + Reciprocal Rank Fusion (RRF) and an extractive answerer. These are explicit, replaceable baselines—not claims of learned semantic embeddings or a transformer cross-encoder. Optional OpenAI and Ollama generation adapters are included.

## Features

- Ingest PDF, DOCX, TXT, Markdown; 20 MB upload limit; SHA-256 duplicate detection; delete/reindex by re-upload.
- Configurable overlapping chunks and page-level provenance.
- Dense baseline, BM25 keyword retrieval, hybrid RRF, and a transparent second-stage lexical reranker.
- Grounded extractive answers by default; optional OpenAI/Ollama generation; citations and abstention when no relevant evidence is found.
- Browser workbench for upload, document management, Q&A, retrieval-mode selection, and evaluation.
- SQLite persistence, FastAPI/OpenAPI docs, Docker Compose, pytest, Ruff, and GitHub Actions.
- Evaluation script and sample dataset reporting Recall@K and MRR.

## Quick start

Python 3.11+ is recommended.

```bash
git clone https://github.com/shreya-karna/RAGForge-Production-Grade-RAG-Engineering-Platform.git
cd RAGForge-Production-Grade-RAG-Engineering-Platform
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows: .venv\Scripts\activate
pip install -e "backend[dev]"
uvicorn app.main:app --app-dir backend --reload
```

Open **http://localhost:8000** for the workbench and **http://localhost:8000/docs** for API docs. No API key is needed for the extractive baseline.

## Docker

```bash
cp .env.example .env
docker compose up --build
```

Then open http://localhost:8000. SQLite data is persisted in the `ragforge_data` volume.

## Optional LLM generation

Set one provider in `.env`:

```dotenv
LLM_PROVIDER=openai
OPENAI_API_KEY=your-key
OPENAI_MODEL=gpt-4o-mini
```

Or use Ollama:

```dotenv
LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://host.docker.internal:11434
OLLAMA_MODEL=llama3.1
```

Never commit secrets. Keep the default extractive provider for offline use.

## API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Health check |
| GET | `/api/documents` | List indexed documents |
| POST | `/api/documents` | Upload and ingest a file (multipart `file`) |
| DELETE | `/api/documents/{id}` | Delete a document and its chunks |
| POST | `/api/query` | Retrieve and answer; modes: `dense`, `bm25`, `hybrid` |
| GET | `/api/metrics` | Corpus and retrieval metadata |
| GET | `/api/evaluations` | Evaluate sample questions across modes |

Example:

```bash
curl -F "file=@handbook.pdf" http://localhost:8000/api/documents
curl -H 'Content-Type: application/json' -d '{"question":"What is the leave policy?","mode":"hybrid"}' http://localhost:8000/api/query
```

## Tests and benchmark

```bash
cd backend
pip install -e ".[dev]"
ruff check app tests
pytest -q
cd ..
python scripts/evaluate.py
```

The benchmark expects documents to be ingested first. Its sample questions are a starter dataset; create a corpus-specific labeled evaluation set before drawing quality conclusions.

## Architecture and roadmap

See [Architecture](docs/ARCHITECTURE.md). The starter keeps component boundaries explicit so a production deployment can swap in Sentence Transformers embeddings, Qdrant, a Cross-Encoder reranker, Postgres, background workers, authentication/ACLs, and tracing without rewriting the API contract.

## Production security

This starter is intended for local/private evaluation. It does **not** include user authentication, per-tenant authorization, malware scanning, rate limiting, or hardened multi-user isolation. Do not expose it publicly until those controls, TLS, secret management, and backup/restore are implemented and tested.

## License

MIT.
