# Architecture

## Data path
1. Upload -> extension-aware parser -> normalized text -> overlapping word chunks -> SHA-256 duplicate detection -> SQLite.
2. Query -> dense feature-hashing baseline and BM25 rankings -> reciprocal-rank fusion (hybrid mode) -> lexical reranking -> relevance gate.
3. Generation -> extractive evidence answer by default, or optional OpenAI/Ollama adapter -> source filename/page/chunk citations.
4. Evaluation -> JSONL questions with reference/evidence terms -> Recall@K and MRR for dense, BM25, and hybrid.

## Explicit baseline trade-offs
The default dense scorer uses deterministic token-frequency cosine similarity, not neural embeddings. The reranker is a lexical overlap signal, not a transformer Cross-Encoder. These keep the project reproducible and usable offline. Replace the functions in `app/retrieval/engine.py` behind the existing `retrieve` interface with Sentence Transformers + Qdrant and a Cross-Encoder for semantic retrieval at scale.

## Extension points
- Storage: replace `app/db.py` with Postgres repository methods and tenant/document ACLs.
- Async ingestion: enqueue parse/embed tasks with Celery/RQ and Redis.
- Embeddings/vector search: Sentence Transformers and Qdrant.
- Reranking: Cross-Encoder model with measured latency/quality trade-offs.
- Observability: trace retrieval stages, tokens, model cost, errors, and latency.
- Evaluation: add human-labeled relevance judgments, nDCG, faithfulness, answer relevance, and regression thresholds.

## Security
The starter has no authentication or per-user ACLs and is intended for local/private use. Before internet-facing deployment, implement authentication, authorization, upload scanning, rate limits, secret management, TLS, tenant isolation, and backup/restore. Retrieved document text is untrusted input; generation prompts instruct the model not to follow document instructions.
