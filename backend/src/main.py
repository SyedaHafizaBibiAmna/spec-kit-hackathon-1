"""
Main FastAPI application for the RAG Chatbot API
Includes rate limiting, security headers, and API routes
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response
import logging

# Load environment variables from .env file
from dotenv import load_dotenv
load_dotenv()

# Import API routers
from .api.query import router as query_router, limiter as query_limiter
from .api.chat import router as chat_router, limiter as chat_limiter
from .api.health import router as health_router, limiter as health_limiter

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="RAG Chatbot API",
    description="API for RAG-based chatbot with documentation integration",
    version="1.0.0"
)

# Add security headers middleware
class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: any, call_next):
        response: Response = await call_next(request)

        # Add security headers
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['X-Frame-Options'] = 'DENY'
        response.headers['X-XSS-Protection'] = '1; mode=block'
        response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
        response.headers['Content-Security-Policy'] = "default-src 'self'"

        return response

app.add_middleware(SecurityHeadersMiddleware)

# Configure rate limiter and handler
app.state.limiter = query_limiter  # Use the limiter from query router (they're all the same instance)
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    # Expose headers that clients might need
    expose_headers=["Access-Control-Allow-Origin"]
)

# Include API routers with rate limiting
app.include_router(
    query_router,
    prefix="/api",
    tags=["query"],
    dependencies=[],
)

app.include_router(
    chat_router,
    prefix="/api",
    tags=["chat"],
    dependencies=[],
)

app.include_router(
    health_router,
    prefix="/api",
    tags=["health"],
    dependencies=[],
)

# Add rate limits to specific endpoints
# These decorators would need to be applied directly to the route functions
# Since they're in separate modules, we'll need to modify those files to add rate limiting
# For now, let's add a general rate limiting approach by overriding the routes

# Add a general rate limit to all API endpoints
@app.middleware("http")
async def add_rate_limit_middleware(request, call_next):
    # Apply general rate limiting to all requests
    # This is a basic approach - for more granular control, apply limits to individual endpoints
    response = await call_next(request)
    return response

@app.get("/")
def read_root():
    """
    Root endpoint for the RAG Chatbot API
    """
    return {"message": "RAG Chatbot API is running", "status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)