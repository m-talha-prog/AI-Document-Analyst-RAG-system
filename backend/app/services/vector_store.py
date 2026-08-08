import json
from pathlib import Path
import faiss
import numpy as np
from app.core.config import get_settings

class VectorStore:
    def __init__(self):
        base = Path(__file__).resolve().parents[2] / "data" / "indexes"
        base.mkdir(parents=True, exist_ok=True)
        self.index_path = base / "documents.faiss"
        self.meta_path = base / "documents.json"
        self.index = None
        self.metadata: list[dict] = []
        self.load()

    def load(self):
        if self.index_path.exists() and self.meta_path.exists():
            self.index = faiss.read_index(str(self.index_path))
            self.metadata = json.loads(self.meta_path.read_text(encoding="utf-8"))

    def add(self, vectors: np.ndarray, metadata: list[dict]):
        if self.index is None:
            self.index = faiss.IndexFlatIP(vectors.shape[1])
        self.index.add(vectors)
        self.metadata.extend(metadata)
        self.save()

    def save(self):
        if self.index is not None:
            faiss.write_index(self.index, str(self.index_path))
            self.meta_path.write_text(json.dumps(self.metadata, ensure_ascii=False), encoding="utf-8")

    def search(self, vector: np.ndarray, top_k: int, document_ids: set[str] | None = None):
        if self.index is None or self.index.ntotal == 0:
            return []
        k = min(max(top_k * 5, top_k), self.index.ntotal)
        scores, ids = self.index.search(vector, k)
        results = []
        for score, idx in zip(scores[0], ids[0]):
            if idx < 0: continue
            item = self.metadata[idx]
            if document_ids and item["document_id"] not in document_ids:
                continue
            results.append({**item, "score": float(score)})
            if len(results) >= top_k:
                break
        return results

    def remove_document(self, document_id: str):
        if self.index is None: return
        keep = [m for m in self.metadata if m["document_id"] != document_id]
        if len(keep) == len(self.metadata): return
        from app.services.embedding_service import embed_texts
        vectors = embed_texts([m["text"] for m in keep]) if keep else None
        self.index = None
        self.metadata = []
        if vectors is not None and len(vectors): self.add(vectors, keep)
        else: self.save()

vector_store = VectorStore()
