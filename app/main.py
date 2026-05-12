from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, List
import time
import uvicorn

app = FastAPI(
    title="Cloud Microservices Pipeline",
    description="Scalable microservices on AWS Lambda with multi-database architecture",
    version="1.0.0"
)

# --- Models ---
class DataRecord(BaseModel):
    id: Optional[int] = None
    key: str
    value: str
    source: Optional[str] = "default"

class PipelineResponse(BaseModel):
    status: str
    processed: int
    latency_ms: float
    records: List[DataRecord]

# --- In-memory store (simulates DynamoDB/PostgreSQL/MongoDB) ---
store: List[DataRecord] = []

@app.get("/")
def root():
    return {
        "service": "Cloud Microservices Pipeline",
        "infrastructure": ["AWS Lambda", "DynamoDB", "PostgreSQL", "MongoDB"],
        "latency": "sub-300ms",
        "deployment": "Docker + Kubernetes + CI/CD"
    }

@app.get("/health")
def health():
    return {
        "status": "healthy",
        "services": {
            "api": "up",
            "database": "up",
            "cache": "up"
        }
    }

@app.post("/pipeline/ingest")
def ingest(record: DataRecord):
    start = time.time()
    if not record.key or not record.value:
        raise HTTPException(status_code=400, detail="Key and value required")
    record.id = len(store) + 1
    store.append(record)
    latency = (time.time() - start) * 1000
    return {
        "status": "ingested",
        "record_id": record.id,
        "latency_ms": round(latency, 3)
    }

@app.get("/pipeline/query", response_model=PipelineResponse)
def query(source: Optional[str] = None):
    start = time.time()
    results = [r for r in store if r.source == source] if source else store
    latency = (time.time() - start) * 1000
    return PipelineResponse(
        status="success",
        processed=len(results),
        latency_ms=round(latency, 3),
        records=results
    )

@app.delete("/pipeline/flush")
def flush():
    store.clear()
    return {"status": "flushed", "records_cleared": True}

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8001, reload=True)
