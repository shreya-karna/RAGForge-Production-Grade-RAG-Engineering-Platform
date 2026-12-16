import hashlib,json,uuid
from ..db import connect
from ..config import settings
from .parsers import parse_file
from .chunking import chunk_text
def ingest(filename: str,data: bytes) -> dict:
    digest=hashlib.sha256(data).hexdigest()
    db=connect()
    existing=db.execute("SELECT id,name FROM documents WHERE sha256=?",(digest,)).fetchone()
    if existing: db.close(); return {"id":existing["id"],"name":existing["name"],"chunks":0,"duplicate":True}
    pages=parse_file(filename,data); doc_id=str(uuid.uuid4()); count=0
    db.execute("INSERT INTO documents(id,name,sha256) VALUES(?,?,?)",(doc_id,filename,digest))
    for page,text in pages:
        for index,part in enumerate(chunk_text(text,settings.chunk_size,settings.chunk_overlap)):
            db.execute("INSERT INTO chunks(id,document_id,content,page,metadata) VALUES(?,?,?,?,?)",
                (str(uuid.uuid4()),doc_id,part,page,json.dumps({"chunk_index":index,"source":filename})))
            count+=1
    db.commit(); db.close()
    return {"id":doc_id,"name":filename,"chunks":count,"duplicate":False}
def list_documents():
    db=connect(); rows=[dict(r) for r in db.execute("SELECT d.id,d.name,d.created_at,COUNT(c.id) chunks FROM documents d LEFT JOIN chunks c ON c.document_id=d.id GROUP BY d.id ORDER BY d.created_at DESC")]; db.close(); return rows
def delete_document(doc_id: str) -> bool:
    db=connect(); db.execute("PRAGMA foreign_keys=ON")
    cur=db.execute("DELETE FROM chunks WHERE document_id=?",(doc_id,)); db.execute("DELETE FROM documents WHERE id=?",(doc_id,))
    db.commit(); deleted=cur.rowcount>0; db.close(); return deleted
def all_chunks():
    db=connect()
    rows=[dict(r) for r in db.execute("SELECT c.id,c.document_id,c.content,c.page,d.name source FROM chunks c JOIN documents d ON d.id=c.document_id")]
    db.close(); return rows
