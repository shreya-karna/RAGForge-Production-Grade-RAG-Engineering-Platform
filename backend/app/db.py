import sqlite3
from pathlib import Path
from .config import settings
def connect():
    url=settings.database_url
    path=url.replace("sqlite:///","") if url.startswith("sqlite:///") else "ragforge.db"
    if path == ":memory:": path=":memory:"
    elif not path.startswith("/"): Path(path).parent.mkdir(parents=True, exist_ok=True)
    db=sqlite3.connect(path, check_same_thread=False)
    db.row_factory=sqlite3.Row
    db.execute("""CREATE TABLE IF NOT EXISTS documents(id TEXT PRIMARY KEY,name TEXT,sha256 TEXT UNIQUE,created_at TEXT DEFAULT CURRENT_TIMESTAMP)""")
    db.execute("""CREATE TABLE IF NOT EXISTS chunks(id TEXT PRIMARY KEY,document_id TEXT,content TEXT,page INTEGER,metadata TEXT,FOREIGN KEY(document_id) REFERENCES documents(id) ON DELETE CASCADE)""")
    db.commit()
    return db
