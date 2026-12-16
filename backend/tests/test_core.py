from app.ingestion.chunking import chunk_text
from app.retrieval.engine import dense_score,bm25_score,reciprocal_rank_fusion,retrieve
def test_chunking_overlap_and_empty():
    assert chunk_text("")==[]
    parts=chunk_text(" ".join(str(i) for i in range(30)),10,2)
    assert len(parts)>1 and parts[0].split()[-2:]==parts[1].split()[:2]
def test_dense_and_bm25_rank_relevant():
    assert dense_score("vector retrieval","vector retrieval uses embeddings")>dense_score("vector retrieval","cooking pasta")
    assert bm25_score("exact keyword","exact keyword match")>bm25_score("exact keyword","unrelated words")
def test_rrf_merges_rankings():
    a={"id":"a","content":"A"}; b={"id":"b","content":"B"}
    result=reciprocal_rank_fusion([[a,b],[b,a]])
    assert result[0]["id"] in {"a","b"} and len(result)==2
def test_retrieve_modes():
    chunks=[{"id":"1","content":"hybrid retrieval combines dense and BM25","source":"a","page":1},{"id":"2","content":"fresh bread recipe","source":"b","page":1}]
    for mode in ("dense","bm25","hybrid"):
        assert retrieve("hybrid retrieval",chunks,mode)
