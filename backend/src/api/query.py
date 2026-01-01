"""
API endpoint for handling user queries to the RAG system
"""
from fastapi import APIRouter, HTTPException, Depends, Request, Header
from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict, Any
import logging
import os
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

from ..services.rag_service import RAGService

# Initialize rate limiter for this router
limiter = Limiter(key_func=get_remote_address)

router = APIRouter()
# Note: FastAPI routers don't have a .state attribute by default
# The limiter is applied to specific routes using decorators

logger = logging.getLogger(__name__)

# API Key configuration for authentication
API_KEY = os.getenv("RAG_API_KEY", "default-test-key")

class QueryRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=2000, description="The user's query text")
    context: Optional[str] = Field(None, max_length=10000, description="Optional context information")
    sessionId: Optional[str] = Field(None, min_length=1, max_length=100, description="Optional session identifier")

    @validator('query')
    def validate_query(cls, v):
        if not v or not v.strip():
            raise ValueError('Query cannot be empty or whitespace only')
        return v.strip()

class Source(BaseModel):
    id: str = Field(..., min_length=1, max_length=100, description="Unique identifier for the source")
    content: str = Field(..., min_length=1, max_length=5000, description="Content of the source document")
    url: str = Field(..., min_length=1, max_length=500, description="URL of the source")
    title: Optional[str] = Field(None, max_length=200, description="Optional title of the source")
    similarityScore: Optional[float] = Field(None, ge=0.0, le=1.0, description="Similarity score between 0 and 1")

class QueryResponse(BaseModel):
    response: str = Field(..., min_length=1, max_length=10000, description="The AI-generated response")
    sources: List[Source] = Field(default=[], max_items=20, description="List of sources used to generate the response")
    sessionId: str = Field(..., min_length=1, max_length=100, description="Session identifier")
    confidence: Optional[float] = Field(None, ge=0.0, le=1.0, description="Confidence score between 0 and 1")

def verify_api_key(
    api_key_query: str = None,
    x_api_key: str = Header(None, alias="X-API-Key")
):
    """Verify API key for authentication from either query parameter or header"""
    # Check both query parameter and header
    api_key = api_key_query or x_api_key

    if not api_key or api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API key")

    return api_key

@router.post("/query", response_model=QueryResponse)
@limiter.limit("10/minute")  # Limit to 10 requests per minute per IP
async def handle_query(request: Request, query_request: QueryRequest, api_key: str = Depends(verify_api_key), _=Depends(lambda: None)):
    """
    Submit a query to the RAG system and receive a contextual response
    """
    try:
        logger.info(f"Processing query: {query_request.query[:50]}...")

        # Initialize RAG service
        rag_service = RAGService()

        # Process the query
        result = await rag_service.process_query(
            query_text=query_request.query,
            context=query_request.context,
            session_id=query_request.sessionId
        )

        return QueryResponse(
            response=result.get('response', ''),
            sources=result.get('sources', []),
            sessionId=result.get('session_id', ''),
            confidence=result.get('confidence')
        )
    except Exception as e:
        logger.error(f"Error processing query: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error processing query")