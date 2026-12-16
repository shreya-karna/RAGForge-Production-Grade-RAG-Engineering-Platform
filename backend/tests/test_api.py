from fastapi.testclient import TestClient
from app.main import app
client=TestClient(app)
def test_health():
    assert client.get("/health").json()["status"]=="ok"
def test_home_and_metrics():
    assert client.get("/").status_code==200
    assert client.get("/api/metrics").status_code==200
def test_query_validation():
    assert client.post("/api/query",json={"question":"?"}).status_code==422
def test_upload_and_delete():
    response=client.post("/api/documents",files={"file":("test.txt",b"RAGForge combines hybrid retrieval and grounded generation.","text/plain")})
    assert response.status_code==200
    doc=response.json()
    assert doc["chunks"]>=1
    answer=client.post("/api/query",json={"question":"What does RAGForge combine?","mode":"hybrid"})
    assert answer.status_code==200 and answer.json()["citations"]
    assert client.delete("/api/documents/"+doc["id"]).status_code==200
