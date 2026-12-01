# FAISS to Qdrant Migration App

A demonstration application showcasing the migration from FAISS (library-based vector search) to Qdrant (database-based vector search) with performance comparisons and explanatory workflows.

## Architecture Overview

### Backend (FastAPI + Python)
- FastAPI REST API serving search endpoints
- FAISS IndexFlatL2 for exact vector search
- Qdrant client for production-ready vector database
- SentenceTransformers (all-MiniLM-L6-v2) for embeddings
- 1000 sample passages with 384-dimensional vectors

### Infrastructure
- Qdrant running in Docker container
- Python virtual environment (.venv) managed with uv
- CORS-enabled API for cross-origin requests

## Running Servers

### Backend (Port 8000)
Currently running at: http://localhost:8000

### Frontend (Port 5173)
Currently running at: http://localhost:5173

## Application Features

### 1. Migration Workflow Tab
Step-by-step migration process:
- **Step 1**: Generate sample data (1000 passages from MS MARCO-style dataset)
- **Step 2**: Build FAISS index (IndexFlatL2 with L2 distance)
- **Step 3**: Migrate to Qdrant (with metadata and COSINE distance)

Features:
- Real-time stats display (FAISS vectors, Qdrant vectors, model info)
- Activity log with timestamps
- Workflow state persistence in session storage

### 2. Sample Data Tab
- Displays 1000 sample passages
- Filterable by text content
- Paginated table view (10 items per page)
- Shows ID, text, and character length

### 3. Search Comparison Tab
Side-by-side comparison of FAISS vs Qdrant:
- Search query input
- Optional metadata filtering (min/max text length)
- Performance metrics (search time in milliseconds)
- Top 5 results from both systems
- Demonstrates Qdrant's metadata filtering advantage

## API Endpoints

### GET /stats
Returns system statistics:
- FAISS indexed vectors count
- Qdrant indexed vectors count
- Model name
- Vector dimension

### POST /search/faiss
Search using FAISS index
```json
{
  "query": "What is a GPU?",
  "k": 5,
  "min_length": 50,
  "max_length": 200
}
```

### POST /search/qdrant
Search using Qdrant with native metadata filtering
```json
{
  "query": "What is a GPU?",
  "k": 5,
  "min_length": 50,
  "max_length": 200
}
```

### POST /search/compare
Compare both search methods simultaneously
Returns both results with performance metrics

## Key Differences: FAISS vs Qdrant

### FAISS Limitations
- No built-in metadata support (requires separate CSV lookup)
- No persistence (data lost on crash unless manually saved)
- Requires manual API wrapper (Flask/FastAPI)
- Post-search filtering only (must filter in Python after retrieval)
- Library, not a service

### Qdrant Advantages
- Native metadata storage and filtering
- Automatic persistence and crash recovery
- Built-in REST API and gRPC support
- Pre-search filtering (reduces search space)
- Production-ready database features

## Performance Results

Based on the article and implementation:
- FAISS: ~0.5-2ms (pure computation, no network)
- Qdrant: ~3-5ms (includes network overhead)
- Trade-off: Slightly slower but production-ready with metadata

## Data Details

- Dataset: MS MARCO-style passages
- Sample size: 1000 passages
- Model: all-MiniLM-L6-v2
- Vector dimension: 384
- Distance metrics: L2 (FAISS), COSINE (Qdrant)

---

## About AI Anytime

This project is by [AI Anytime](https://aianytime.net). Tutorials are on [YouTube](https://www.youtube.com/@AIAnytime).

Related reading: [Is RAG still relevant?](https://aianytime.net/blog/rag-is-not-dead)
