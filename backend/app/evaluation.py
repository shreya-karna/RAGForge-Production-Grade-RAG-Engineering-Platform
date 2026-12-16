from .retrieval.engine import retrieve
def evaluate(rows,chunks,mode="hybrid",k=5):
    recalls=[]; reciprocal=[]
    for row in rows:
        hits=retrieve(row["question"],chunks,mode,k,k)
        expected=set(t.lower() for t in row.get("evidence_terms",[]))
        rank=next((i for i,h in enumerate(hits,1) if expected and any(t in h["content"].lower() for t in expected)),None)
        recalls.append(1.0 if rank else 0.0); reciprocal.append(1/rank if rank else 0.0)
    n=len(rows) or 1
    return {"questions":len(rows),"recall_at_k":sum(recalls)/n,"mrr":sum(reciprocal)/n}
