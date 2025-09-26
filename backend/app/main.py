from fastapi import FastAPI
from pydantic import BaseModel
from .rag.vectorstore import VectorStore
from .rag.rag_pipeline import rag_answer
import os
from typing import Optional

app = FastAPI(title="Clinical Insight Bot API")

# Initialize vector store (lazy load)
VS = VectorStore(
    index_path=os.getenv("INDEX_PATH", "./data/index/faiss_index"),
    model_name=os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
)

class Filters(BaseModel):
    hadm_id: Optional[str] = None
    note_id: Optional[str] = None
    category: Optional[str] = None
    source_contains: Optional[str] = None

class SearchRequest(BaseModel):
    query: str
    top_k: Optional[int] = None          # final results returned
    fetch_k: Optional[int] = 100         # how many to retrieve before filtering
    filters: Optional[Filters] = None

class AskRequest(BaseModel):
    question: str
    top_k: Optional[int] = None
    fetch_k: Optional[int] = 100
    filters: Optional[Filters] = None

@app.get("/")
def root():
    return {
        "message": "Clinical Insight Bot API",
        "version": "1.0.0",
        "endpoints": {
            "health": "/health",
            "search": "/search",
            "ask": "/ask",
            "docs": "/docs",
            "redoc": "/redoc"
        }
    }

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/search")
def search(req: SearchRequest):
    top_k = req.top_k or int(os.getenv("TOP_K", "5"))
    results = VS.search(
        req.query,
        top_k=top_k,
        fetch_k=req.fetch_k or 100,
        filters=(req.filters.model_dump() if req.filters else None)
    )
    return {"results": results}

@app.post("/ask")
def ask(req: AskRequest):
    top_k = req.top_k or int(os.getenv("TOP_K", "5"))
    contexts = VS.search(
        req.question,
        top_k=top_k,
        fetch_k=req.fetch_k or 100,
        filters=(req.filters.model_dump() if req.filters else None)
    )
    answer = rag_answer(req.question, contexts)
    return {"answer": answer, "contexts": contexts}