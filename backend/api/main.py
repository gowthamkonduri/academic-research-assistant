from __future__ import annotations

import time
import uuid
from typing import List, Dict, Any

from fastapi import FastAPI, HTTPException, status, Depends, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from prometheus_fastapi_instrumentator import Instrumentator

# internal modules
from generation.generate_answer import generate_answer

from common.settings import get_settings, AppSettings
from common.logging_config import logger
from retrieval.openai_embed import embed_text
from retrieval.pinecone_client import get_pinecone_index, query_pinecone_index

# app definition
app = FastAPI(
    title="RAG Assistant API", 
    version="1.0",
    description="Enterprise-grade RAG interface for MS Research"
)

# for monitoring and metrics
Instrumentator().instrument(app).expose(app)

# get initial settings for CORS setup
initial_settings = get_settings()

app.add_middleware(
    CORSMiddleware,
    allow_origins=initial_settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Pydantic Models ---
class QueryRequest(BaseModel):
    question: str = Field(
        ..., 
        min_length=3, 
        max_length=500, 
        description="User query regarding Multiple Sclerosis"
    )

class Citation(BaseModel):
    source: str
    page_hint: str
    snippet: str
    score: float

class QueryResponse(BaseModel):
    answer: str
    citations: List[Citation] = Field(default_factory=list)
    refused: bool = False
    processing_time_ms: float

# dependency to get Pinecone index
def get_pinecone_service():
    """Lazy loads the Pinecone index."""
    try:
        return get_pinecone_index()
    except Exception as e:
        logger.critical(f"Failed to connect to Vector DB: {e}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE, 
            detail="Search service temporarily unavailable"
        )

# api endpoints
@app.get("/health", status_code=status.HTTP_200_OK)
def health(settings: AppSettings = Depends(get_settings)) -> Dict[str, str]:
    """Kubernetes liveness probe endpoint."""
    return {
        "status": "ok", 
        "env": settings.environment,
        "version": app.version
    }

@app.post("/query", response_model=QueryResponse, status_code=status.HTTP_200_OK)
def query_endpoint( payload: QueryRequest, settings: AppSettings = Depends(get_settings),
    index = Depends(get_pinecone_service) ) -> QueryResponse:

    request_id = str(uuid.uuid4())
    start_time = time.time()
    logger.info(f"[{request_id}] Processing query: '{payload.question[:50]}...'")

    try:
        # embedding
        query_vector = embed_text(payload.question)

        # retrieval
        matches = query_pinecone_index(index, query_vector, top_k=settings.top_k_retrieval)

        # if no matches found
        if not matches:
            logger.warning(f"[{request_id}] No matches found.")
            return QueryResponse(
                answer="No relevant documents found in the knowledge base.",
                citations=[],
                refused=True,
                processing_time_ms=(time.time() - start_time) * 1000
            )

        # using threshold to refuse low confidence queries
        top_score = matches[0].get('score', 0)
        if top_score < settings.relevance_threshold:
            logger.info(f"[{request_id}] Refused. Score {top_score:.4f} < {settings.relevance_threshold}")
            return QueryResponse(
                answer="I couldn't find sufficient information in the provided documents to answer that confidentally.",
                citations=[],
                refused=True,
                processing_time_ms=(time.time() - start_time) * 1000
            )

        # preparing citations for response
        citations = [
            Citation(
                source=m.get("metadata", {}).get("source_name", "unknown"),
                page_hint=str(m.get("metadata", {}).get("page", "N/A")),
                snippet=m.get("metadata", {}).get("text", "")[:200],
                score=m.get("score", 0.0)
            ) for m in matches
        ]

        # answer genration 
        answer = generate_answer(payload.question, matches)

        elapsed = (time.time() - start_time) * 1000
        logger.info(f"[{request_id}] Success. Time: {elapsed:.2f}ms")

        return QueryResponse(
            answer=answer,
            citations=citations,
            refused=False,
            processing_time_ms=elapsed
        )

    except Exception as e:
        logger.error(f"[{request_id}] Unexpected error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An internal error occurred while processing your request."
        )