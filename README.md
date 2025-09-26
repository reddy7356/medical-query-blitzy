# Medical Query Blitzy

A FastAPI-based medical query system with RAG (Retrieval-Augmented Generation) capabilities for searching and analyzing medical case reports.

## Features

- **Semantic Search**: Search medical documents using natural language queries
- **RAG Pipeline**: Generate intelligent responses based on medical context
- **Patient Filtering**: Filter results by patient ID, note ID, category, and source
- **Auto-reload**: Development server with automatic reload on code changes
- **Docker Support**: Containerized deployment with Docker

## API Endpoints

- `GET /` - API information and available endpoints
- `GET /health` - Health check
- `GET /docs` - Interactive API documentation (Swagger UI)
- `GET /redoc` - Alternative API documentation
- `POST /search` - Search medical documents
- `POST /ask` - Ask questions and get AI-generated responses

## Quick Start

### Prerequisites

- Python 3.9+
- pip
- Docker (optional)

### Local Development

1. **Clone the repository**
   ```bash
   git clone <your-github-repo-url>
   cd medical-query-blitzy
   ```

2. **Create virtual environment**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the server**
   ```bash
   # Basic server
   make run
   
   # Development server with auto-reload
   make dev
   
   # Enhanced development server
   python dev_server.py
   ```

5. **Access the API**
   - API: http://localhost:8000
   - Documentation: http://localhost:8000/docs

### Docker Development

```bash
# Run with Docker and auto-reload
make dev-docker
```

## Usage Examples

### Search Medical Documents

```bash
curl -X POST "http://localhost:8000/search" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "diabetes management",
    "top_k": 5,
    "fetch_k": 100,
    "filters": { "hadm_id": "23194424" }
  }'
```

### Ask Questions

```bash
curl -X POST "http://localhost:8000/ask" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What was the treatment plan for this patient?",
    "top_k": 3,
    "filters": { "hadm_id": "23194424" }
  }'
```

## Project Structure

```
medical-query-blitzy/
├── backend/
│   └── app/
│       ├── main.py              # FastAPI application
│       └── rag/
│           ├── rag_pipeline.py  # RAG pipeline
│           └── vectorstore.py   # Vector store implementation
├── data/
│   ├── cases/                   # Medical case files
│   └── index/                   # FAISS index files
├── ingestion/
│   └── ingest_cases.py          # Data ingestion script
├── dev_server.py                # Enhanced development server
├── docker-compose.yml           # Docker configuration
├── docker-compose.dev.yml       # Development Docker configuration
├── Dockerfile                   # Docker image definition
├── Makefile                     # Build and run commands
└── requirements.txt             # Python dependencies
```

## Configuration

### Environment Variables

- `INDEX_PATH`: Path to FAISS index (default: `./data/index/faiss_index`)
- `CASES_DIR`: Path to medical cases directory (default: `./data/cases`)
- `EMBEDDING_MODEL`: Sentence transformer model (default: `sentence-transformers/all-MiniLM-L6-v2`)
- `TOP_K`: Default number of results to return (default: `5`)

### Available Commands

```bash
make run          # Run basic server
make dev          # Run development server with auto-reload
make dev-docker   # Run with Docker and auto-reload
make ingest       # Ingest medical cases
make test         # Run tests
make install      # Install dependencies
make install-dev  # Install development dependencies
```

## Data Ingestion

To ingest medical cases into the vector store:

```bash
python ingestion/ingest_cases.py
```

## API Documentation

Once the server is running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Development

### Auto-reload Features

The development server includes:
- **File watching**: Automatically restarts on Python file changes
- **Smart restart throttling**: Prevents rapid restarts
- **Real-time logging**: See server output in real-time
- **Graceful shutdown**: Clean exit with Ctrl+C

### Adding New Endpoints

1. Add your endpoint to `backend/app/main.py`
2. The server will automatically reload
3. Test using the interactive docs at `/docs`

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For questions or issues, please open an issue on GitHub or contact the development team.