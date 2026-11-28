import sqlite3
from pathlib import Path
from langchain_community.vectorstores import FAISS
from .config import settings
from .llm import get_embeddings


class LongTermMemory:
    def __init__(self):
        self.index_dir = Path(settings.data_dir) / "faiss_index"
        self.db = sqlite3.connect(Path(settings.data_dir) /
                                  "memory.db", check_same_thread=False)
        self.db.execute("CREATE TABLE IF NOT EXISTS facts("
                        "id INTEGER PRIMARY KEY, text TEXT, ts TEXT DEFAULT CURRENT_TIMESTAMP)")
        self.emb = get_embeddings()
        self.index = self._load()

    def _load(self):
        if (self.index_dir / "index.faiss").exists():
            # Safe only because WE wrote this file. Never load an index from an untrusted source.
            return FAISS.load_local(str(self.index_dir), self.emb, allow_dangerous_deserialization=True)
        rows = [r[0] for r in self.db.execute("SELECT text FROM facts")]
        # rebuild from SQLite if the index file is missing
        return FAISS.from_texts(rows, self.emb) if rows else None

    def add(self, text: str):
        self.db.execute("INSERT INTO facts(text) VALUES (?)", (text,))
        self.db.commit()
        if self.index is None:
            self.index = FAISS.from_texts([text], self.emb)
        else:
            self.index.add_texts([text])
        self.index.save_local(str(self.index_dir))

    def search(self, query: str, k: int = 4) -> list[str]:
        if self.index is None or not query.strip():
            return []
        return [d.page_content for d in self.index.similarity_search(query, k=k)]


memory = LongTermMemory()
