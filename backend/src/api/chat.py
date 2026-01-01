"""
API endpoint for context-aware chat functionality in the RAG system
"""
from fastapi import APIRouter, HTTPException, Depends, Request, Header
from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict, Any
import logging
import os
from slowapi import Limiter
from slowapi.util import get_remote_address

from ..services.rag_service import RAGService
from ..services.session_service import SessionService

# Initialize rate limiter for this router
limiter = Limiter(key_func=get_remote_address)

router = APIRouter()
# Note: FastAPI routers don't have a .state attribute by default
# The limiter is applied to specific routes using decorators

logger = logging.getLogger(__name__)

# API Key configuration for authentication
API_KEY = os.getenv("RAG_API_KEY", "default-test-key")

class Message(BaseModel):
    role: str = Field(..., pattern="^(user|assistant)$", description="Role of the message sender")
    content: str = Field(..., min_length=1, max_length=5000, description="Content of the message")

    @validator('content')
    def validate_content(cls, v):
        if not v or not v.strip():
            raise ValueError('Message content cannot be empty or whitespace only')
        return v.strip()

class ChatRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=2000, description="The user's query text")
    context: Optional[Dict[str, Any]] = Field(None, max_length=10000, description="Optional context information")
    sessionId: Optional[str] = Field(None, min_length=1, max_length=100, description="Optional session identifier")
    history: Optional[List[Message]] = Field(None, max_items=50, description="Conversation history")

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

class ChatResponse(BaseModel):
    response: str = Field(..., min_length=1, max_length=10000, description="The AI-generated response")
    sources: List[Source] = Field(default=[], max_items=20, description="List of sources used to generate the response")
    sessionId: str = Field(..., min_length=1, max_length=100, description="Session identifier")
    confidence: Optional[float] = Field(None, ge=0.0, le=1.0, description="Confidence score between 0 and 1")
    followupQuestions: Optional[List[str]] = Field(None, max_items=5, description="Optional follow-up questions")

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

@router.post("/chat", response_model=ChatResponse)
@limiter.limit("8/minute")  # Chat endpoints have moderate rate limits
async def handle_chat(request: Request, chat_request: ChatRequest, api_key: str = Depends(verify_api_key), _=Depends(lambda: None)):
    """
    Submit a chat message with conversation context and receive a contextual response
    """
    try:
        logger.info(f"Processing chat request with context-aware features for session: {chat_request.sessionId}")

        # Initialize services
        rag_service = RAGService()
        session_service = SessionService()

        # Process the query with context
        result = await rag_service.process_query(
            query_text=chat_request.query,
            context=chat_request.context,
            session_id=chat_request.sessionId
        )

        # Add to session history if session exists
        if result.get('session_id'):
            await session_service.add_interaction(
                session_id=result['session_id'],
                query=chat_request.query,
                response=result.get('response', ''),
                sources=result.get('sources', [])
            )

        # Prepare follow-up questions (mock implementation)
        followup_questions = [
            "What other aspects of this topic would you like to know?",
            f"Would you like more details about {chat_request.query.split()[0] if chat_request.query.split() else 'this subject'}?"
        ] if chat_request.query.split() else []

        return ChatResponse(
            response=result.get('response', ''),
            sources=result.get('sources', []),
            sessionId=result.get('session_id', ''),
            confidence=result.get('confidence'),
            followupQuestions=followup_questions
        )
    except Exception as e:
        logger.error(f"Error processing chat request: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error processing chat request")

@router.get("/chat/{session_id}")
@limiter.limit("20/minute")  # History retrieval can be more frequent
async def get_conversation_history(request: Request, session_id: str, api_key: str = Depends(verify_api_key), _=Depends(lambda: None)):
    """
    Retrieve conversation history for a specific session
    """
    try:
        logger.info(f"Retrieving conversation history for session: {session_id}")

        session_service = SessionService()
        history = await session_service.get_session_history(session_id)

        return {
            "sessionId": session_id,
            "history": history,
            "timestamp": __import__('datetime').datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"Error retrieving conversation history: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error retrieving conversation history")

@router.delete("/chat/{session_id}")
@limiter.limit("5/minute")  # Clear history should be less frequent
async def clear_conversation_history(request: Request, session_id: str, api_key: str = Depends(verify_api_key), _=Depends(lambda: None)):
    """
    Clear conversation history for a specific session
    """
    try:
        logger.info(f"Clearing conversation history for session: {session_id}")

        session_service = SessionService()
        success = await session_service.clear_session_history(session_id)

        if not success:
            raise HTTPException(status_code=404, detail="Session not found")

        return {
            "sessionId": session_id,
            "status": "cleared",
            "timestamp": __import__('datetime').datetime.utcnow().isoformat()
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error clearing conversation history: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error clearing conversation history")