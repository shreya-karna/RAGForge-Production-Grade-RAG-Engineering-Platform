import time
from pathlib import Path
from fastapi import FastAPI,UploadFile,File,HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel,Field
from .config import settings
from .db import connect
from .ingestion.service import ingest,list_documents,delete_document,all_chunks
from .retrieval.engine import retrieve
from .generation import generate_answer
from .evaluation import evaluate
app=FastAPI(title="RAGForge API",version="1.0.0",description="Inspectable RAG ingestion, hybrid retrieval, grounded Q&A and evaluation.")
class QueryRequest(BaseModel):
    question:str=Field(min_length=2,max_length=4000)
    mode:str="hybrid"
    top_k:int=Field(default=8,ge=1,le=50)
@app.on_event("startup")
def startup():
    db=connect(); db.close()
@app.get("/health")
def health(): return {"status":"ok","service":"ragforge"}
@app.get("/",response_class=HTMLResponse)
def home():
    here=Path(__file__).resolve()
    candidates=[here.parents[2]/"frontend"/"index.html",here.parents[1]/"frontend"/"index.html"]
    page=next((p for p in candidates if p.exists()),None)
    if page is None: raise HTTPException(500,"Frontend assets are missing")
    return HTMLResponse(page.read_text())
@app.get("/api/documents")
def documents(): return {"documents":list_documents()}
@app.post("/api/documents")
async def upload(file:UploadFile=File(...)):
    try:
        data=await file.read()
        if len(data)>20*1024*1024: raise HTTPException(413,"File exceeds 20 MB limit")
        if not data: raise HTTPException(400,"Empty file")
        return ingest(file.filename or "upload.txt",data)
    except ValueError as e: raise HTTPException(400,str(e))
@app.delete("/api/documents/{doc_id}")
def remove(doc_id:str):
    if not delete_document(doc_id): raise HTTPException(404,"Document not found")
    return {"deleted":True,"id":doc_id}
@app.post("/api/query")
def query(req:QueryRequest):
    if req.mode not in {"dense","bm25","hybrid"}: raise HTTPException(422,"mode must be dense, bm25, or hybrid")
    started=time.perf_counter(); hits=retrieve(req.question,all_chunks(),req.mode,req.top_k,settings.rerank_top_k)
    if not hits or hits[0].get("rerank_score",0)<settings.min_relevance_score:
        answer="I don't have enough evidence in the indexed documents to answer that question."; provider="abstain"
    else:
        try: answer,provider=generate_answer(req.question,hits)
        except Exception as e: raise HTTPException(502,f"Generation provider error: {e}")
    citations=[{"index":i+1,"document":h["source"],"page":h["page"],"chunk_id":h["id"],"excerpt":h["content"][:280]} for i,h in enumerate(hits)]
    return {"answer":answer,"citations":citations,"retrieval_mode":req.mode,"provider":provider,"latency_ms":round((time.perf_counter()-started)*1000,2),"retrieved":len(hits)}
@app.get("/api/metrics")
def metrics():
    docs=list_documents(); chunks=all_chunks()
    return {"documents":len(docs),"chunks":len(chunks),"storage":"sqlite","retrieval_modes":["dense","bm25","hybrid"]}
@app.get("/api/evaluations")
def evaluations():
    here=Path(__file__).resolve()
    candidates=[here.parents[2]/"datasets"/"evaluation.jsonl",here.parents[1]/"datasets"/"evaluation.jsonl"]
    dataset=next((p for p in candidates if p.exists()),None)
    if dataset is None: raise HTTPException(500,"Evaluation dataset is missing")
    import json
    rows=[json.loads(x) for x in dataset.read_text().splitlines() if x.strip()]
    chunks=all_chunks()
    return {"dataset_size":len(rows),"results":{m:evaluate(rows,chunks,m) for m in ["dense","bm25","hybrid"]}}
