"""
API endpoints for vector validation
"""
from fastapi import FastAPI, HTTPException, Depends, Request
from typing import List, Optional
import logging
import time
from pydantic import BaseModel
from fastapi.responses import HTMLResponse
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
import re
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response
import secrets

from .validation_engine import ValidationEngine
from .qdrant_client import QdrantClientWrapper
from .models import ValidationResult


# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SingleValidationRequest(BaseModel):
    """
    Request model for single validation query
    """
    query_text: str
    expected_document_ids: Optional[List[str]] = []
    top_k: Optional[int] = 5
    similarity_threshold: Optional[float] = 0.7


class BatchValidationRequest(BaseModel):
    """
    Request model for batch validation
    """
    queries: List[SingleValidationRequest]
    batch_size: Optional[int] = 10
    max_workers: Optional[int] = 5


class PipelineValidationRequest(BaseModel):
    """
    Request model for comprehensive pipeline validation
    """
    num_samples: Optional[int] = 100
    top_k: Optional[int] = 5
    similarity_threshold: Optional[float] = 0.7
    validation_type: Optional[str] = "comprehensive"


class SingleValidationResponse(BaseModel):
    """
    Response model for single validation result
    """
    id: str
    query_id: str
    retrieved_chunks: List[dict]
    validation_metrics: dict
    execution_time: float
    status: str
    timestamp: str


class BatchValidationResponse(BaseModel):
    """
    Response model for batch validation result
    """
    id: str
    query_count: int
    results: List[SingleValidationResponse]
    summary_metrics: dict
    execution_time: float
    timestamp: str


class PipelineValidationResponse(BaseModel):
    """
    Response model for pipeline validation result
    """
    id: str
    validation_type: str
    metrics: dict
    detailed_results: Optional[List[SingleValidationResponse]]
    summary_report: str
    execution_time: float
    timestamp: str


# Initialize rate limiter
limiter = Limiter(key_func=get_remote_address)
app = FastAPI(title="Vector Retrieval Validation API", version="1.0.0")

# Add security headers middleware
class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        response: Response = await call_next(request)

        # Add security headers
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['X-Frame-Options'] = 'DENY'
        response.headers['X-XSS-Protection'] = '1; mode=block'
        response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
        response.headers['Content-Security-Policy'] = "default-src 'self'"

        return response

app.add_middleware(SecurityHeadersMiddleware)
app.state.limiter = limiter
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


def get_validation_engine():
    """
    Dependency to get validation engine instance
    """
    return ValidationEngine()


def validate_input_text(text: str, max_length: int = 1000) -> str:
    """
    Validate and sanitize input text
    """
    if not text:
        raise HTTPException(status_code=400, detail="Input text cannot be empty")

    if len(text) > max_length:
        raise HTTPException(status_code=400, detail=f"Input text exceeds maximum length of {max_length} characters")

    # Sanitize input to prevent injection attacks
    sanitized = re.sub(r'[<>"\']', '', text)  # Remove potentially dangerous characters

    return sanitized


@app.get("/")
def read_root():
    """
    Health check endpoint
    """
    return {"message": "Vector Retrieval Validation API is running"}


@app.post("/api/validation/single", response_model=SingleValidationResponse)
@limiter.limit("10/minute")
def validate_single_query_endpoint(
    request: SingleValidationRequest,
    validation_engine: ValidationEngine = Depends(get_validation_engine),
    _: Request = None
):
    """
    Validate a single retrieval query against the vector database
    """
    try:
        # Validate and sanitize input
        query_text = validate_input_text(request.query_text, max_length=500)

        # Validate expected_document_ids
        if request.expected_document_ids:
            for doc_id in request.expected_document_ids:
                if len(doc_id) > 100:
                    raise HTTPException(status_code=400, detail="Document ID exceeds maximum length")
                # Basic sanitization of document IDs
                if re.search(r'[<>"\']', doc_id):
                    raise HTTPException(status_code=400, detail="Invalid characters in document ID")

        logger.info(f"Validating query: {query_text[:50]}...")

        # Perform the validation
        result = validation_engine.validate_single_query(
            query_text=query_text,
            expected_document_ids=request.expected_document_ids,
            top_k=request.top_k,
            similarity_threshold=request.similarity_threshold
        )

        # Format the response
        response = SingleValidationResponse(
            id=result.id,
            query_id=result.query_id,
            retrieved_chunks=[
                {
                    'id': chunk.id,
                    'content': chunk.content,
                    'similarity_score': chunk.similarity_score,
                    'source_document': chunk.source_document,
                    'metadata': chunk.metadata,
                    'position': chunk.position
                }
                for chunk in result.retrieved_chunks
            ],
            validation_metrics={
                'precision': result.validation_metrics.precision,
                'recall': result.validation_metrics.recall,
                'f1_score': result.validation_metrics.f1_score,
                'mean_reciprocal_rank': result.validation_metrics.mean_reciprocal_rank,
                'latency': result.validation_metrics.latency,
                'throughput': result.validation_metrics.throughput,
                'relevance_score': result.validation_metrics.relevance_score
            },
            execution_time=result.execution_time,
            status=result.status,
            timestamp=result.timestamp.isoformat()
        )

        logger.info(f"Validation completed with status: {result.status}")
        return response

    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        logger.error(f"Validation failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Validation failed: {str(e)}")


@app.post("/api/validation/batch", response_model=BatchValidationResponse)
@limiter.limit("5/minute")
def validate_batch_queries_endpoint(
    request: BatchValidationRequest,
    validation_engine: ValidationEngine = Depends(get_validation_engine),
    _: Request = None
):
    """
    Validate multiple retrieval queries in batch mode
    """
    try:
        # Apply security limits
        if len(request.queries) > 50:  # Limit batch size
            raise HTTPException(status_code=400, detail="Batch size exceeds maximum allowed (50 queries)")

        logger.info(f"Validating batch of {len(request.queries)} queries")

        # Convert request queries to the format expected by the validation engine
        queries_data = []
        for query_request in request.queries:
            # Validate and sanitize each query
            query_text = validate_input_text(query_request.query_text, max_length=500)

            # Validate expected_document_ids
            expected_ids = []
            if query_request.expected_document_ids:
                for doc_id in query_request.expected_document_ids:
                    if len(doc_id) > 100:
                        raise HTTPException(status_code=400, detail="Document ID exceeds maximum length")
                    # Basic sanitization of document IDs
                    if re.search(r'[<>"\']', doc_id):
                        raise HTTPException(status_code=400, detail="Invalid characters in document ID")
                    expected_ids.append(doc_id)

            queries_data.append({
                'query_text': query_text,
                'expected_ids': expected_ids,
                'top_k': query_request.top_k,
                'similarity_threshold': query_request.similarity_threshold
            })

        # Perform the batch validation
        start_time = time.time()
        results = validation_engine.validate_batch_queries(
            queries=queries_data,
            batch_size=request.batch_size
        )
        execution_time = time.time() - start_time

        # Format the response
        formatted_results = []
        for result in results:
            formatted_result = SingleValidationResponse(
                id=result.id,
                query_id=result.query_id,
                retrieved_chunks=[
                    {
                        'id': chunk.id,
                        'content': chunk.content,
                        'similarity_score': chunk.similarity_score,
                        'source_document': chunk.source_document,
                        'metadata': chunk.metadata,
                        'position': chunk.position
                    }
                    for chunk in result.retrieved_chunks
                ],
                validation_metrics={
                    'precision': result.validation_metrics.precision,
                    'recall': result.validation_metrics.recall,
                    'f1_score': result.validation_metrics.f1_score,
                    'mean_reciprocal_rank': result.validation_metrics.mean_reciprocal_rank,
                    'latency': result.validation_metrics.latency,
                    'throughput': result.validation_metrics.throughput,
                    'relevance_score': result.validation_metrics.relevance_score
                },
                execution_time=result.execution_time,
                status=result.status,
                timestamp=result.timestamp.isoformat()
            )
            formatted_results.append(formatted_result)

        # Calculate summary metrics
        if results:
            avg_precision = sum(r.validation_metrics.precision for r in results) / len(results)
            avg_recall = sum(r.validation_metrics.recall for r in results) / len(results)
            avg_f1 = sum(r.validation_metrics.f1_score for r in results) / len(results)
            avg_latency = sum(r.validation_metrics.latency for r in results) / len(results)
            avg_relevance = sum(r.validation_metrics.relevance_score for r in results) / len(results)
        else:
            avg_precision = avg_recall = avg_f1 = avg_latency = avg_relevance = 0

        response = BatchValidationResponse(
            id=f"batch_{int(start_time)}",
            query_count=len(request.queries),
            results=formatted_results,
            summary_metrics={
                'avg_precision': avg_precision,
                'avg_recall': avg_recall,
                'avg_f1_score': avg_f1,
                'avg_latency': avg_latency,
                'avg_relevance_score': avg_relevance
            },
            execution_time=execution_time,
            timestamp=start_time
        )

        logger.info(f"Batch validation completed for {len(request.queries)} queries")
        return response

    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        logger.error(f"Batch validation failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Batch validation failed: {str(e)}")


@app.post("/api/validation/pipeline", response_model=PipelineValidationResponse)
@limiter.limit("2/minute")
def run_comprehensive_validation_endpoint(
    request: PipelineValidationRequest,
    validation_engine: ValidationEngine = Depends(get_validation_engine),
    _: Request = None
):
    """
    Run comprehensive pipeline validation
    """
    try:
        # Apply security limits
        if request.num_samples > 1000:  # Limit number of samples to prevent resource exhaustion
            raise HTTPException(status_code=400, detail="Number of samples exceeds maximum allowed (1000)")

        logger.info(f"Running comprehensive validation with {request.num_samples} samples")

        # Perform the comprehensive validation
        result = validation_engine.run_comprehensive_validation(
            num_samples=request.num_samples,
            top_k=request.top_k,
            similarity_threshold=request.similarity_threshold
        )

        # Format detailed results if included
        detailed_results = None
        if request.validation_type == "comprehensive" and 'detailed_results' in result:
            detailed_results = []
            for detail_result in result['detailed_results']:
                formatted_result = SingleValidationResponse(
                    id=detail_result.id,
                    query_id=detail_result.query_id,
                    retrieved_chunks=[
                        {
                            'id': chunk.id,
                            'content': chunk.content,
                            'similarity_score': chunk.similarity_score,
                            'source_document': chunk.source_document,
                            'metadata': chunk.metadata,
                            'position': chunk.position
                        }
                        for chunk in detail_result.retrieved_chunks
                    ],
                    validation_metrics={
                        'precision': detail_result.validation_metrics.precision,
                        'recall': detail_result.validation_metrics.recall,
                        'f1_score': detail_result.validation_metrics.f1_score,
                        'mean_reciprocal_rank': detail_result.validation_metrics.mean_reciprocal_rank,
                        'latency': detail_result.validation_metrics.latency,
                        'throughput': detail_result.validation_metrics.throughput,
                        'relevance_score': detail_result.validation_metrics.relevance_score
                    },
                    execution_time=detail_result.execution_time,
                    status=detail_result.status,
                    timestamp=detail_result.timestamp.isoformat()
                )
                detailed_results.append(formatted_result)

        response = PipelineValidationResponse(
            id=result['id'],
            validation_type=result['validation_type'],
            metrics={
                'success_rate': result['success_rate'],
                'avg_precision': result['avg_precision'],
                'avg_recall': result['avg_recall'],
                'avg_f1_score': result['avg_f1_score'],
                'avg_relevance_score': result['avg_relevance_score'],
                'avg_latency': result['avg_latency'],
                'throughput': result['throughput'],
                'total_execution_time': result['total_execution_time']
            },
            detailed_results=detailed_results,
            summary_report=f"Comprehensive validation completed with {result['total_queries']} queries. Success rate: {result['success_rate']:.2f}, Avg precision: {result['avg_precision']:.2f}",
            execution_time=result['total_execution_time'],
            timestamp=result['timestamp']
        )

        logger.info(f"Comprehensive validation completed with success rate: {result['success_rate']:.2f}")
        return response

    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        logger.error(f"Comprehensive validation failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Comprehensive validation failed: {str(e)}")


@app.get("/api/validation/health")
def health_check(validation_engine: ValidationEngine = Depends(get_validation_engine)):
    """
    Health check for the validation service and its dependencies
    """
    try:
        # Check Qdrant connection
        qdrant_healthy = validation_engine.qdrant_client.health_check()

        # Check if we can perform a simple search operation
        validation_service_healthy = True
        try:
            # Test with a simple operation
            vector_count = validation_engine.qdrant_client.count_vectors()
        except:
            validation_service_healthy = False

        overall_status = "healthy"
        if not qdrant_healthy:
            overall_status = "degraded" if validation_service_healthy else "unavailable"

        health_response = {
            "status": overall_status,
            "timestamp": time.time(),
            "services": {
                "qdrant": {
                    "status": "healthy" if qdrant_healthy else "unavailable",
                    "details": "Qdrant connection successful" if qdrant_healthy else "Unable to connect to Qdrant"
                },
                "validation_service": {
                    "status": "healthy" if validation_service_healthy else "unavailable",
                    "details": "Validation service operational" if validation_service_healthy else "Validation service error"
                }
            }
        }

        # Add additional metrics if available
        try:
            vector_count = validation_engine.qdrant_client.count_vectors()
            health_response["metrics"] = {
                "vector_count": vector_count
            }
        except:
            pass  # Don't fail health check if metrics collection fails

        return health_response

    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        return {
            "status": "unavailable",
            "timestamp": time.time(),
            "services": {
                "qdrant": {
                    "status": "unavailable",
                    "details": f"Health check error: {str(e)}"
                },
                "validation_service": {
                    "status": "unavailable",
                    "details": f"Health check error: {str(e)}"
                }
            }
        }


@app.get("/api/validation/health/extended")
def extended_health_check(validation_engine: ValidationEngine = Depends(get_validation_engine)):
    """
    Extended health check with more detailed metrics
    """
    try:
        import psutil
        import os

        # Check Qdrant connection
        qdrant_healthy = validation_engine.qdrant_client.health_check()

        # Get system metrics
        cpu_percent = psutil.cpu_percent(interval=1)
        memory_percent = psutil.virtual_memory().percent
        disk_usage = psutil.disk_usage('/').percent

        # Get vector count
        try:
            vector_count = validation_engine.qdrant_client.count_vectors()
        except:
            vector_count = 0

        return {
            "status": "healthy" if qdrant_healthy else "degraded",
            "timestamp": time.time(),
            "services": {
                "qdrant": {
                    "status": "healthy" if qdrant_healthy else "unavailable",
                    "details": "Qdrant connection successful" if qdrant_healthy else "Unable to connect to Qdrant"
                }
            },
            "system_metrics": {
                "cpu_percent": cpu_percent,
                "memory_percent": memory_percent,
                "disk_usage_percent": disk_usage,
                "process_memory_mb": psutil.Process(os.getpid()).memory_info().rss / 1024 / 1024
            },
            "data_metrics": {
                "vector_count": vector_count
            }
        }
    except Exception as e:
        logger.error(f"Extended health check failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Extended health check failed: {str(e)}")


@app.get("/dashboard", response_class=HTMLResponse)
def dashboard(validation_engine: ValidationEngine = Depends(get_validation_engine)):
    """
    Health monitoring dashboard interface
    """
    # Get health information
    health_status = validation_engine.run_health_monitoring_check()
    vector_count = health_status.get('vector_count', 'N/A')
    response_time = health_status.get('response_time', 'N/A')

    # Get metrics
    metrics = validation_engine.collect_pipeline_metrics()

    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Vector Validation Dashboard</title>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 20px; background-color: #f5f5f5; }}
            .container {{ max-width: 1200px; margin: 0 auto; background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
            .header {{ text-align: center; margin-bottom: 30px; }}
            .status-card {{ display: flex; justify-content: space-around; margin-bottom: 30px; flex-wrap: wrap; }}
            .status-item {{ background: #f8f9fa; padding: 20px; margin: 10px; border-radius: 5px; text-align: center; min-width: 200px; }}
            .status-value {{ font-size: 2em; font-weight: bold; }}
            .healthy {{ color: #28a745; }}
            .warning {{ color: #ffc107; }}
            .critical {{ color: #dc3545; }}
            .metrics-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px; }}
            .metric-card {{ border: 1px solid #dee2e6; border-radius: 5px; padding: 15px; }}
            .metric-title {{ font-weight: bold; margin-bottom: 10px; }}
            .refresh-btn {{ background: #007bff; color: white; border: none; padding: 10px 20px; border-radius: 5px; cursor: pointer; margin-top: 20px; }}
            .refresh-btn:hover {{ background: #0056b3; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>Vector Retrieval Validation Dashboard</h1>
                <p>Real-time monitoring of the validation pipeline</p>
            </div>

            <div class="status-card">
                <div class="status-item">
                    <div class="metric-title">Overall Status</div>
                    <div class="status-value {'healthy' if health_status.get('overall_status') == 'healthy' else 'warning' if health_status.get('overall_status') == 'degraded' else 'critical'}">
                        {health_status.get('overall_status', 'unknown').title()}
                    </div>
                </div>

                <div class="status-item">
                    <div class="metric-title">Vector Count</div>
                    <div class="status-value">{vector_count}</div>
                </div>

                <div class="status-item">
                    <div class="metric-title">Response Time</div>
                    <div class="status-value">{f'{response_time:.3f}s' if isinstance(response_time, (int, float)) else response_time}</div>
                </div>

                <div class="status-item">
                    <div class="metric-title">Qdrant Connection</div>
                    <div class="status-value {'healthy' if health_status.get('qdrant_connection') else 'critical'}">
                        {'Connected' if health_status.get('qdrant_connection') else 'Disconnected'}
                    </div>
                </div>
            </div>

            <div class="metrics-grid">
                <div class="metric-card">
                    <div class="metric-title">Service Status</div>
                    <p><strong>Qdrant:</strong> {health_status.get('details', {}).get('qdrant', 'Unknown')}</p>
                    <p><strong>Validation Engine:</strong> {health_status.get('details', {}).get('validation_engine', 'Unknown')}</p>
                    <p><strong>Metrics Calculator:</strong> {health_status.get('details', {}).get('metrics_calculator', 'Unknown')}</p>
                </div>

                <div class="metric-card">
                    <div class="metric-title">System Metrics</div>
                    <p><strong>Performance Status:</strong> {health_status.get('performance_status', 'Unknown')}</p>
                    <p><strong>Vector Count:</strong> {vector_count}</p>
                    <p><strong>Timestamp:</strong> {time.ctime(health_status.get('timestamp', time.time()))}</p>
                </div>

                <div class="metric-card">
                    <div class="metric-title">Health Recommendations</div>
                    <ul>
                        {"".join([f'<li>{rec}</li>' for rec in health_status.get('recommendations', [])])}
                    </ul>
                </div>
            </div>

            <button class="refresh-btn" onclick="location.reload()">Refresh Dashboard</button>
        </div>

        <script>
            // Auto-refresh every 30 seconds
            setTimeout(function() {{
                location.reload();
            }}, 30000);
        </script>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)


@app.get("/api/validation/dashboard/metrics")
def get_dashboard_metrics(validation_engine: ValidationEngine = Depends(get_validation_engine)):
    """
    Get metrics for the dashboard
    """
    # Get health information
    health_status = validation_engine.run_health_monitoring_check()

    # Collect additional metrics
    metrics = validation_engine.collect_pipeline_metrics()

    # Aggregate metrics over time
    aggregated = validation_engine.aggregate_metrics_over_time(time_window_hours=1)

    return {
        "current_metrics": metrics,
        "aggregated_metrics": aggregated,
        "health_status": health_status
    }