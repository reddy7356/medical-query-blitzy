# syntax=docker/dockerfile:1
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV INDEX_PATH=/app/data/index/faiss_index
ENV CASES_DIR=/app/data/cases
ENV EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
ENV TOP_K=5

EXPOSE 8000
CMD ["uvicorn", "backend.app.main:app", "--host", "0.0.0.0", "--port", "8000"]
