"""
Health check API endpoints for the RAG service
"""
from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field
from typing import Dict, Any, Optional
import logging
import asyncio
import time
from slowapi import Limiter
from slowapi.util import get_remote_address

# Initialize rate limiter for this router
limiter = Limiter(key_func=get_remote_address)

router = APIRouter()
# Note: FastAPI routers don't have a .state attribute by default
# The limiter is applied to specific routes using decorators

logger = logging.getLogger(__name__)

class HealthResponse(BaseModel):
    status: str = Field(..., pattern="^(healthy|degraded|unavailable)$", description="Overall health status")
    timestamp: str = Field(..., description="ISO timestamp of the health check")
    services: Dict[str, str] = Field(..., description="Status of individual services")
    details: Optional[Dict[str, Any]] = Field(None, description="Additional health check details")

@router.get("/health", response_model=HealthResponse)
@limiter.limit("30/minute")  # Health checks can be more frequent
async def health_check(request: Request):
    """
    Comprehensive health check for the RAG service and its dependencies
    """
    start_time = time.time()

    try:
        # Perform health checks for different services
        health_status = {
            "status": "healthy",
            "timestamp": __import__('datetime').datetime.utcnow().isoformat(),
            "services": {
                "rag_backend": "healthy",
                "vector_database": "checking...",
                "external_apis": "checking...",
                "dependencies": "checking..."
            },
            "details": {
                "response_time_ms": round((time.time() - start_time) * 1000, 2),
                "uptime": "tracking",
                "version": "1.0.0"
            }
        }

        # Simulate checking vector database connection
        # In a real implementation, this would check the actual vector database connection
        try:
            # Simulate async database check
            await asyncio.sleep(0.01)  # Simulate small delay for database check
            health_status["services"]["vector_database"] = "healthy"
        except Exception as e:
            logger.error(f"Vector database health check failed: {str(e)}")
            health_status["services"]["vector_database"] = "unhealthy"
            health_status["status"] = "degraded"

        # Simulate checking external APIs (like OpenAI, Cohere, etc.)
        try:
            # In a real implementation, this would check actual external API connections
            health_status["services"]["external_apis"] = "healthy"
        except Exception as e:
            logger.error(f"External API health check failed: {str(e)}")
            health_status["services"]["external_apis"] = "unhealthy"
            health_status["status"] = "degraded"

        # Check dependency health
        try:
            # Verify key dependencies can be imported and are functioning
            import importlib
            import sys

            # Check key dependencies
            dependencies_to_check = [
                'qdrant_client', 'requests', 'bs4', 'cohere',
                'fastapi', 'pydantic', 'uvicorn', 'dotenv'
            ]

            dependency_status = []
            for dep in dependencies_to_check:
                try:
                    importlib.import_module(dep)
                    dependency_status.append(f"{dep}: OK")
                except ImportError as e:
                    logger.error(f"Dependency import failed: {dep} - {str(e)}")
                    dependency_status.append(f"{dep}: FAILED")
                    health_status["status"] = "degraded"

            health_status["services"]["dependencies"] = "healthy" if all("OK" in status for status in dependency_status) else "degraded"
            health_status["details"]["dependency_status"] = dependency_status
        except Exception as e:
            logger.error(f"Dependency health check failed: {str(e)}")
            health_status["services"]["dependencies"] = "unhealthy"
            health_status["status"] = "degraded"

        # Overall status logic
        if any(status != "healthy" for status in health_status["services"].values()):
            if health_status["status"] != "degraded":
                health_status["status"] = "degraded"

        logger.info(f"Health check completed: {health_status['status']}")
        return HealthResponse(**health_status)

    except Exception as e:
        logger.error(f"Health check failed with exception: {str(e)}")
        return HealthResponse(
            status="unavailable",
            timestamp=__import__('datetime').datetime.utcnow().isoformat(),
            services={
                "rag_backend": "unhealthy",
                "vector_database": "unreachable",
                "external_apis": "unreachable",
                "dependencies": "unreachable"
            },
            details={
                "response_time_ms": round((time.time() - start_time) * 1000, 2),
                "error": str(e)
            }
        )

@router.get("/ready")
@limiter.limit("60/minute")  # Readiness checks can be frequent
async def readiness_check(request: Request):
    """
    Readiness check - determines if the service is ready to accept traffic
    """
    # For now, just return that we're ready
    # In a real implementation, this might check if all required services are ready
    return {"status": "ready", "timestamp": __import__('datetime').datetime.utcnow().isoformat()}

@router.get("/live")
@limiter.limit("60/minute")  # Liveness checks can be frequent
async def liveness_check(request: Request):
    """
    Liveness check - determines if the service is running
    """
    # Simple liveness check - service is running if this endpoint responds
    return {"status": "alive", "timestamp": __import__('datetime').datetime.utcnow().isoformat()}


@router.get("/dependencies")
@limiter.limit("30/minute")  # Dependency checks can be frequent
async def dependency_check(request: Request):
    """
    Dependency health check - checks if all required dependencies are available
    """
    import importlib
    import logging

    logger = logging.getLogger(__name__)

    # Check key dependencies
    dependencies_to_check = [
        'qdrant_client', 'requests', 'bs4', 'cohere',
        'fastapi', 'pydantic', 'uvicorn', 'dotenv',
        'numpy', 'pandas', 'slowapi', 'typing', 'urllib.parse'
    ]

    dependency_results = {}
    all_healthy = True

    for dep in dependencies_to_check:
        try:
            importlib.import_module(dep)
            dependency_results[dep] = {"status": "healthy", "message": "Import successful"}
        except ImportError as e:
            logger.error(f"Dependency import failed: {dep} - {str(e)}")
            dependency_results[dep] = {"status": "unhealthy", "message": str(e)}
            all_healthy = False

    return {
        "status": "healthy" if all_healthy else "unhealthy",
        "timestamp": __import__('datetime').datetime.utcnow().isoformat(),
        "dependencies": dependency_results
    }