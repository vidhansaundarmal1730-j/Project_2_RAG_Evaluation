
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.documents import router as documents_router
from app.api.evaluations import router as evaluations_router
from app.api.query import router as query_router

app = FastAPI(
    title="RAG Evaluation & Observability Framework",
    description=(
        "A framework for evaluating and monitoring "
        "Retrieval-Augmented Generation applications."
    ),
    version="0.1.0",
)

default_origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:8080",
    "http://127.0.0.1:8080",
]

configured_origins = os.getenv("CORS_ORIGINS", "")

allowed_origins = (
    [origin.strip() for origin in configured_origins.split(",") if origin.strip()]
    if configured_origins
    else default_origins
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(documents_router)
app.include_router(query_router)
app.include_router(evaluations_router)


@app.get("/", tags=["Root"])
async def root():
    return {
        "message": "RAG Evaluation Framework API is running",
        "status": "healthy",
        "version": "0.1.0",
    }


@app.get("/health", tags=["Health"])
async def health_check():
    return {
        "status": "healthy",
        "service": "rag-evaluation-api",
    }
