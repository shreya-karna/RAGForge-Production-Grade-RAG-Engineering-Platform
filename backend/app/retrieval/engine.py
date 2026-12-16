import math,re
from collections import Counter,defaultdict
TOKEN=re.compile(r"[a-z0-9]+")
def terms(text): return TOKEN.findall(text.lower())
def dense_score(query,document):
    # Deterministic feature-hashing baseline; replace with a learned embedding backend for semantic production workloads.
    q=Counter(terms(query)); d=Counter(terms(document))
    if not q or not d: return 0.0
    dot=sum(v*d.get(k,0) for k,v in q.items())
    return dot/(math.sqrt(sum(v*v for v in q.values()))*math.sqrt(sum(v*v for v in d.values())) or 1)
def bm25_score(query,document,avg_len=100):
    q=terms(query); d=terms(document)
    if not q or not d:return 0.0
    counts=Counter(d); score=0.0; k1=1.5; b=.75
    for term in set(q):
        tf=counts[term]
        if tf: score += (tf*(k1+1))/(tf+k1*(1-b+b*len(d)/max(avg_len,1)))
    return score
def reciprocal_rank_fusion(rankings,k=60):
    scores=defaultdict(float); items={}
    for ranking in rankings:
        for rank,item in enumerate(ranking,1):
            key=item["id"]; scores[key]+=1/(k+rank); items[key]=item
    return sorted(({**items[key],"fusion_score":score} for key,score in scores.items()),key=lambda x:x["fusion_score"],reverse=True)
def retrieve(query,chunks,mode="hybrid",top_k=8,rerank_k=5):
    if not chunks:return []
    avg=sum(len(terms(c["content"])) for c in chunks)/len(chunks)
    dense=sorted(chunks,key=lambda c:dense_score(query,c["content"]),reverse=True)[:top_k]
    sparse=sorted(chunks,key=lambda c:bm25_score(query,c["content"],avg),reverse=True)[:top_k]
    if mode=="dense": candidates=[{**c,"retrieval_score":dense_score(query,c["content"])} for c in dense]
    elif mode=="bm25": candidates=[{**c,"retrieval_score":bm25_score(query,c["content"],avg)} for c in sparse]
    else: candidates=reciprocal_rank_fusion([dense,sparse])
    # Transparent lexical cross-signal reranker baseline; pluggable for a cross-encoder.
    for c in candidates:
        c["rerank_score"]=dense_score(query,c["content"])+0.08*len(set(terms(query))&set(terms(c["content"])))
    return sorted(candidates,key=lambda c:c["rerank_score"],reverse=True)[:rerank_k]
