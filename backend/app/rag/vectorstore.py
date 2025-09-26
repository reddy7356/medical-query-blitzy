import os
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer
from pathlib import Path
import json
from typing import Optional

class VectorStore:
    def __init__(self, index_path: str, model_name: str):
        self.index_path = index_path
        self.meta_path = index_path + "_meta.json"
        self.model = SentenceTransformer(model_name)
        self.index = None
        self.texts = []
        self.metadatas = []
        self._load()

    def _load(self):
        ip = Path(self.index_path)
        if ip.exists():
            self.index = faiss.read_index(self.index_path)
            with open(self.meta_path, "r") as f:
                meta = json.load(f)
            self.texts = meta["texts"]
            self.metadatas = meta["metadatas"]
        else:
            self.index = None
            self.texts = []
            self.metadatas = []

    def save(self):
        if self.index is not None:
            Path(self.meta_path).parent.mkdir(parents=True, exist_ok=True)
            faiss.write_index(self.index, self.index_path)
            with open(self.meta_path, "w") as f:
                json.dump({"texts": self.texts, "metadatas": self.metadatas}, f)

    def build(self, chunks, metadatas):
        embeddings = self.model.encode(chunks, convert_to_numpy=True, normalize_embeddings=True)
        d = embeddings.shape[1]
        index = faiss.IndexFlatIP(d)
        index.add(embeddings.astype(np.float32))
        self.index = index
        self.texts = list(chunks)
        self.metadatas = list(metadatas)
        self.save()

    def add(self, chunks, metadatas):
        if self.index is None:
            return self.build(chunks, metadatas)
        embeddings = self.model.encode(chunks, convert_to_numpy=True, normalize_embeddings=True)
        self.index.add(embeddings.astype(np.float32))
        self.texts.extend(chunks)
        self.metadatas.extend(metadatas)
        self.save()

    def _passes_filters(self, meta: dict, filters: dict) -> bool:
        if not filters:
            return True
        # exact matches
        for key in ("hadm_id", "note_id", "category"):
            val = filters.get(key)
            if val and (str(meta.get(key)) != str(val)):
                return False
        # substring match for source
        src_contains = filters.get("source_contains")
        if src_contains:
            src = str(meta.get("source", ""))
            if src_contains not in src:
                return False
        return True

    def search(self, query: str, top_k: int = 5, fetch_k: int = 100, filters: Optional[dict] = None):
        """
        fetch_k: how many neighbors to retrieve before applying metadata filters.
        top_k: how many to return after filtering.
        """
        if self.index is None or len(self.texts) == 0:
            return []

        # encode query
        q = self.model.encode([query], convert_to_numpy=True, normalize_embeddings=True).astype(np.float32)

        # fetch a larger pool
        fetch_k = max(fetch_k, top_k)
        D, I = self.index.search(q, fetch_k)

        # build candidate list with metadata
        candidates = []
        for score, idx in zip(D[0], I[0]):
            if idx == -1:
                continue
            meta = self.metadatas[idx]
            if self._passes_filters(meta, filters or {}):
                candidates.append({
                    "text": self.texts[idx],
                    "score": float(score),
                    "metadata": meta
                })
            if len(candidates) >= top_k:
                break

        # If filters were too strict and we didn't hit top_k, just return whatever matched
        return candidates
