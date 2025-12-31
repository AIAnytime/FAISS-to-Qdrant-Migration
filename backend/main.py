from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import faiss
import numpy as np
import pandas as pd
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient
from qdrant_client.models import Filter, FieldCondition, Range, MatchValue
import time
import os

app = FastAPI(title="FAISS to Qdrant Migration Demo")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DATA_PATH = '../data'
INDEX_PATH = '../data/my_index.faiss'
QDRANT_URL = "http://localhost:6333"
COLLECTION_NAME = "ms_marco_passages"
MODEL_NAME = 'all-MiniLM-L6-v2'

model = None
faiss_index = None
df_meta = None
qdrant_client = None

class SearchRequest(BaseModel):
    query: str
    k: int = 5
    min_length: Optional[int] = None
    max_length: Optional[int] = None

class SearchResult(BaseModel):
    id: int
    text: str
    score: float
    text_length: int

class ComparisonResult(BaseModel):
    query: str
    faiss_time_ms: float
    qdrant_time_ms: float
    faiss_results: List[SearchResult]
    qdrant_results: List[SearchResult]

class StatsResponse(BaseModel):
    faiss_indexed: int
    qdrant_indexed: int
    model_name: str
    vector_dimension: int

class StatusResponse(BaseModel):
    success: bool
    message: str
    details: Optional[dict] = None

@app.on_event("startup")
async def startup_event():
    global model, faiss_index, df_meta, qdrant_client
    
    print("Loading SentenceTransformer model...")
    model = SentenceTransformer(MODEL_NAME)
    
    print("Loading FAISS index...")
    if os.path.exists(INDEX_PATH):
        faiss_index = faiss.read_index(INDEX_PATH)
        print(f"FAISS index loaded: {faiss_index.ntotal} vectors")
    
    print("Loading metadata CSV...")
    if os.path.exists(f'{DATA_PATH}/passages.csv'):
        df_meta = pd.read_csv(f'{DATA_PATH}/passages.csv')
        print(f"Metadata loaded: {len(df_meta)} entries")
    
    print("Connecting to Qdrant...")
    qdrant_client = QdrantClient(url=QDRANT_URL)
    print("Qdrant client connected")

@app.get("/")
async def root():
    return {
        "message": "FAISS to Qdrant Migration Demo API",
        "endpoints": {
            "/stats": "Get system statistics",
            "/search/faiss": "Search using FAISS",
            "/search/qdrant": "Search using Qdrant",
            "/search/compare": "Compare both methods"
        }
    }

@app.get("/stats", response_model=StatsResponse)
async def get_stats():
    faiss_count = faiss_index.ntotal if faiss_index else 0
    
    try:
        qdrant_count = qdrant_client.count(COLLECTION_NAME).count
    except:
        qdrant_count = 0
    
    vector_dim = 384
    if os.path.exists(f'{DATA_PATH}/embeddings.npy'):
        embeddings = np.load(f'{DATA_PATH}/embeddings.npy')
        vector_dim = embeddings.shape[1]
    
    return StatsResponse(
        faiss_indexed=faiss_count,
        qdrant_indexed=qdrant_count,
        model_name=MODEL_NAME,
        vector_dimension=vector_dim
    )

@app.post("/search/faiss", response_model=List[SearchResult])
async def search_faiss(request: SearchRequest):
    if faiss_index is None or df_meta is None:
        raise HTTPException(status_code=503, detail="FAISS index not loaded")
    
    query_vector = model.encode([request.query])
    D, I = faiss_index.search(query_vector, k=request.k)
    
    results = []
    for rank, idx in enumerate(I[0]):
        if idx < len(df_meta):
            text = df_meta.iloc[idx]['text']
            text_length = len(text)
            
            if request.min_length and text_length < request.min_length:
                continue
            if request.max_length and text_length > request.max_length:
                continue
            
            results.append(SearchResult(
                id=int(idx),
                text=text,
                score=float(D[0][rank]),
                text_length=text_length
            ))
    
    return results

@app.post("/search/qdrant", response_model=List[SearchResult])
async def search_qdrant(request: SearchRequest):
    if qdrant_client is None:
        raise HTTPException(status_code=503, detail="Qdrant client not connected")
    
    query_vector = model.encode(request.query).tolist()
    
    search_filter = None
    if request.min_length or request.max_length:
        conditions = []
        if request.min_length:
            conditions.append(
                FieldCondition(
                    key="text_length",
                    range=Range(gte=request.min_length)
                )
            )
        if request.max_length:
            conditions.append(
                FieldCondition(
                    key="text_length",
                    range=Range(lte=request.max_length)
                )
            )
        search_filter = Filter(must=conditions)
    
    try:
        search_results = qdrant_client.query_points(
            collection_name=COLLECTION_NAME,
            query=query_vector,
            query_filter=search_filter,
            limit=request.k
        ).points
        
        results = []
        for hit in search_results:
            results.append(SearchResult(
                id=hit.id,
                text=hit.payload['text'],
                score=float(hit.score),
                text_length=hit.payload['text_length']
            ))
        
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Qdrant search failed: {str(e)}")

@app.post("/search/compare", response_model=ComparisonResult)
async def compare_search(request: SearchRequest):
    query_vector = model.encode(request.query)
    
    start_f = time.perf_counter()
    faiss_input = np.array([query_vector], dtype='float32')
    D, I = faiss_index.search(faiss_input, k=request.k)
    faiss_time = (time.perf_counter() - start_f) * 1000
    
    faiss_results = []
    for rank, idx in enumerate(I[0]):
        if idx < len(df_meta):
            text = df_meta.iloc[idx]['text']
            faiss_results.append(SearchResult(
                id=int(idx),
                text=text,
                score=float(D[0][rank]),
                text_length=len(text)
            ))
    
    start_q = time.perf_counter()
    qdrant_search = qdrant_client.query_points(
        collection_name=COLLECTION_NAME,
        query=query_vector.tolist(),
        limit=request.k
    ).points
    qdrant_time = (time.perf_counter() - start_q) * 1000
    
    qdrant_results = []
    for hit in qdrant_search:
        qdrant_results.append(SearchResult(
            id=hit.id,
            text=hit.payload['text'],
            score=float(hit.score),
            text_length=hit.payload['text_length']
        ))
    
    return ComparisonResult(
        query=request.query,
        faiss_time_ms=faiss_time,
        qdrant_time_ms=qdrant_time,
        faiss_results=faiss_results,
        qdrant_results=qdrant_results
    )

@app.post("/workflow/generate-data", response_model=StatusResponse)
async def generate_data():
    try:
        from prepare_data import prepare_data
        prepare_data()
        
        return StatusResponse(
            success=True,
            message="Data generated successfully",
            details={"count": 1000, "dimension": 384}
        )
    except Exception as e:
        return StatusResponse(
            success=False,
            message=f"Failed to generate data: {str(e)}"
        )

@app.post("/workflow/build-faiss", response_model=StatusResponse)
async def build_faiss():
    global faiss_index, df_meta
    try:
        if not os.path.exists(f'{DATA_PATH}/embeddings.npy'):
            return StatusResponse(
                success=False,
                message="Embeddings not found. Please generate data first."
            )
        
        embeddings = np.load(f'{DATA_PATH}/embeddings.npy')
        d = embeddings.shape[1]
        
        faiss_index = faiss.IndexFlatL2(d)
        faiss_index.add(embeddings)
        
        faiss.write_index(faiss_index, INDEX_PATH)
        
        df_meta = pd.read_csv(f'{DATA_PATH}/passages.csv')
        
        return StatusResponse(
            success=True,
            message="FAISS index built successfully",
            details={"vectors": faiss_index.ntotal, "dimension": d}
        )
    except Exception as e:
        return StatusResponse(
            success=False,
            message=f"Failed to build FAISS index: {str(e)}"
        )

@app.post("/workflow/migrate-qdrant", response_model=StatusResponse)
async def migrate_qdrant():
    try:
        from qdrant_client.models import VectorParams, Distance, HnswConfigDiff, PointStruct
        
        if not os.path.exists(f'{DATA_PATH}/embeddings.npy'):
            return StatusResponse(
                success=False,
                message="Embeddings not found. Please generate data first."
            )
        
        try:
            qdrant_client.delete_collection(collection_name=COLLECTION_NAME)
        except:
            pass
        
        qdrant_client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(
                size=384,
                distance=Distance.COSINE
            ),
            hnsw_config=HnswConfigDiff(
                m=16,
                ef_construct=100
            )
        )
        
        embeddings = np.load(f'{DATA_PATH}/embeddings.npy')
        df_meta_local = pd.read_csv(f'{DATA_PATH}/passages.csv')
        
        points_batch = []
        BATCH_SIZE = 100
        
        for i, row in df_meta_local.iterrows():
            payload = {
                "passage_id": int(row['id']),
                "text": row['text'],
                "text_length": len(str(row['text'])),
                "dataset_source": "msmarco_passages"
            }
            
            points_batch.append(PointStruct(
                id=int(row['id']),
                vector=embeddings[i].tolist(),
                payload=payload
            ))
            
            if len(points_batch) >= BATCH_SIZE:
                qdrant_client.upsert(
                    collection_name=COLLECTION_NAME,
                    points=points_batch
                )
                points_batch = []
        
        if points_batch:
            qdrant_client.upsert(
                collection_name=COLLECTION_NAME,
                points=points_batch
            )
        
        count = qdrant_client.count(COLLECTION_NAME).count
        
        return StatusResponse(
            success=True,
            message="Migrated to Qdrant successfully",
            details={"vectors": count, "collection": COLLECTION_NAME}
        )
    except Exception as e:
        return StatusResponse(
            success=False,
            message=f"Failed to migrate to Qdrant: {str(e)}"
        )

@app.post("/workflow/reset", response_model=StatusResponse)
async def reset_workflow():
    global faiss_index, df_meta
    try:
        deleted_files = []
        
        if os.path.exists(f'{DATA_PATH}/embeddings.npy'):
            os.remove(f'{DATA_PATH}/embeddings.npy')
            deleted_files.append('embeddings.npy')
        
        if os.path.exists(f'{DATA_PATH}/passages.csv'):
            os.remove(f'{DATA_PATH}/passages.csv')
            deleted_files.append('passages.csv')
        
        if os.path.exists(f'{DATA_PATH}/ids.npy'):
            os.remove(f'{DATA_PATH}/ids.npy')
            deleted_files.append('ids.npy')
        
        if os.path.exists(INDEX_PATH):
            os.remove(INDEX_PATH)
            deleted_files.append('my_index.faiss')
        
        try:
            qdrant_client.delete_collection(collection_name=COLLECTION_NAME)
            deleted_files.append('qdrant collection')
        except:
            pass
        
        faiss_index = None
        df_meta = None
        
        return StatusResponse(
            success=True,
            message="Workflow reset successfully",
            details={"deleted_files": deleted_files}
        )
    except Exception as e:
        return StatusResponse(
            success=False,
            message=f"Failed to reset workflow: {str(e)}"
        )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
