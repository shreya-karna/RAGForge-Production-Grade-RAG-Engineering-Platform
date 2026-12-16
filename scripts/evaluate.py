"""Offline retrieval benchmark over the currently indexed local corpus."""
import json
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
from app.ingestion.service import all_chunks
from app.retrieval.engine import retrieve

def main():
    chunks = all_chunks()
    if not chunks:
        raise SystemExit("No indexed chunks. Start RAGForge and upload documents first.")
    rows = [json.loads(line) for line in (ROOT / "datasets/evaluation.jsonl").read_text().splitlines() if line.strip()]
    for mode in ("dense", "bm25", "hybrid"):
        hits = reciprocal = 0
        for row in rows:
            results = retrieve(row["question"], chunks, mode, top_k=5, rerank_k=5)
            terms = row.get("evidence_terms", [])
            rank = next((i for i, hit in enumerate(results, 1) if any(t.lower() in hit["content"].lower() for t in terms)), None)
            if rank:
                hits += 1
                reciprocal += 1 / rank
        n = len(rows) or 1
        print(f"{mode:8} Recall@5={hits/n:.3f} MRR={reciprocal/n:.3f} questions={len(rows)}")
if __name__ == "__main__":
    main()
