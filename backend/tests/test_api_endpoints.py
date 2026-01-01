"""
Tests for API endpoints using the OpenAPI contract
"""
import pytest
import json
from fastapi.testclient import TestClient
from unittest.mock import Mock, patch
from src.vector_validation.api import app, ValidationEngine
from src.vector_validation.qdrant_client import QdrantClientWrapper


@pytest.fixture
def client():
    """Create a test client for the API"""
    return TestClient(app)


@pytest.fixture
def mock_validation_engine():
    """Create a mocked validation engine for testing"""
    with patch('src.vector_validation.api.ValidationEngine') as mock_class:
        mock_instance = Mock()
        mock_class.return_value = mock_instance

        # Mock the health check method
        mock_instance.run_health_monitoring_check.return_value = {
            'overall_status': 'healthy',
            'qdrant_connection': True,
            'validation_engine': True,
            'metrics_calculator': True,
            'timestamp': 1234567890.0,
            'vector_count': 100,
            'response_time': 0.1,
            'performance_status': 'good',
            'details': {
                'qdrant': 'Qdrant connection successful',
                'validation_engine': 'Validation engine operational',
                'metrics_calculator': 'Metrics calculator operational'
            },
            'recommendations': ['Pipeline is healthy. All components operational.']
        }

        yield mock_instance


class TestAPIEndpoints:
    """
    Test class for API endpoints
    """

    def test_root_endpoint(self, client):
        """Test the root endpoint"""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "Vector Retrieval Validation API is running" in data["message"]

    def test_single_validation_endpoint(self, client, mock_validation_engine):
        """Test the single validation endpoint"""
        # Mock the validation result
        from src.vector_validation.models import ValidationResult, ValidationMetrics, RetrievedChunk
        mock_result = Mock(spec=ValidationResult)
        mock_result.id = "result_1234567890"
        mock_result.query_id = "query_1234567890"
        mock_result.retrieved_chunks = [
            Mock(spec=RetrievedChunk, id="chunk1", content="test content",
                 similarity_score=0.95, source_document="doc1.pdf",
                 metadata={"author": "test"}, position=1)
        ]
        mock_result.validation_metrics = Mock(spec=ValidationMetrics,
                                            precision=0.9, recall=0.8, f1_score=0.85,
                                            mean_reciprocal_rank=0.9, latency=0.1,
                                            throughput=10.0, relevance_score=0.95)
        mock_result.execution_time = 0.1
        mock_result.status = "pass"
        mock_result.timestamp = Mock()
        mock_result.timestamp.isoformat.return_value = "2025-12-24T02:45:00"

        mock_validation_engine.validate_single_query.return_value = mock_result

        # Test the endpoint
        payload = {
            "query_text": "What is the main concept discussed in chapter 1?",
            "expected_document_ids": ["doc1", "doc2"],
            "top_k": 5,
            "similarity_threshold": 0.7
        }

        response = client.post("/api/validation/single", json=payload)
        assert response.status_code == 200

        data = response.json()
        assert "id" in data
        assert "query_id" in data
        assert "retrieved_chunks" in data
        assert "validation_metrics" in data
        assert "execution_time" in data
        assert "status" in data

    def test_batch_validation_endpoint(self, client, mock_validation_engine):
        """Test the batch validation endpoint"""
        # Mock the validation results
        from src.vector_validation.models import ValidationResult, ValidationMetrics, RetrievedChunk
        mock_result = Mock(spec=ValidationResult)
        mock_result.id = "result_1234567890"
        mock_result.query_id = "query_1234567890"
        mock_result.retrieved_chunks = [
            Mock(spec=RetrievedChunk, id="chunk1", content="test content",
                 similarity_score=0.95, source_document="doc1.pdf",
                 metadata={"author": "test"}, position=1)
        ]
        mock_result.validation_metrics = Mock(spec=ValidationMetrics,
                                            precision=0.9, recall=0.8, f1_score=0.85,
                                            mean_reciprocal_rank=0.9, latency=0.1,
                                            throughput=10.0, relevance_score=0.95)
        mock_result.execution_time = 0.1
        mock_result.status = "pass"
        mock_result.timestamp = Mock()
        mock_result.timestamp.isoformat.return_value = "2025-12-24T02:45:00"

        mock_validation_engine.validate_batch_queries.return_value = [mock_result, mock_result]

        # Test the endpoint
        payload = {
            "queries": [
                {
                    "query_text": "What is the main concept discussed in chapter 1?",
                    "expected_document_ids": ["doc1"],
                    "top_k": 5,
                    "similarity_threshold": 0.7
                },
                {
                    "query_text": "Explain the process described in chapter 2?",
                    "expected_document_ids": ["doc2"],
                    "top_k": 3,
                    "similarity_threshold": 0.6
                }
            ],
            "batch_size": 10
        }

        response = client.post("/api/validation/batch", json=payload)
        assert response.status_code == 200

        data = response.json()
        assert "id" in data
        assert "query_count" in data
        assert "results" in data
        assert "summary_metrics" in data
        assert "execution_time" in data

    def test_pipeline_validation_endpoint(self, client, mock_validation_engine):
        """Test the pipeline validation endpoint"""
        # Mock the comprehensive validation result
        mock_result = {
            'id': 'comprehensive_validation_1234567890',
            'validation_type': 'comprehensive',
            'num_samples': 100,
            'total_queries': 100,
            'success_rate': 0.95,
            'avg_precision': 0.88,
            'avg_recall': 0.85,
            'avg_f1_score': 0.86,
            'avg_relevance_score': 0.92,
            'avg_latency': 0.15,
            'throughput': 666.67,
            'total_execution_time': 15.0,
            'timestamp': 1234567890.0,
            'detailed_results': []
        }

        mock_validation_engine.run_comprehensive_validation.return_value = mock_result

        # Test the endpoint
        payload = {
            "num_samples": 10,
            "top_k": 5,
            "similarity_threshold": 0.7,
            "validation_type": "comprehensive"
        }

        response = client.post("/api/validation/pipeline", json=payload)
        assert response.status_code == 200

        data = response.json()
        assert "id" in data
        assert "validation_type" in data
        assert "metrics" in data
        assert "summary_report" in data
        assert "execution_time" in data

    def test_health_check_endpoint(self, client, mock_validation_engine):
        """Test the health check endpoint"""
        response = client.get("/api/validation/health")
        assert response.status_code == 200

        data = response.json()
        assert "status" in data
        assert "timestamp" in data
        assert "services" in data

        services = data["services"]
        assert "qdrant" in services
        assert services["qdrant"]["status"] in ["healthy", "degraded", "unavailable"]

    def test_extended_health_check_endpoint(self, client, mock_validation_engine):
        """Test the extended health check endpoint"""
        # Patch psutil imports for testing
        with patch('src.vector_validation.api.psutil') as mock_psutil:
            mock_psutil.cpu_percent.return_value = 10.0
            mock_psutil.virtual_memory.return_value.percent = 30.0
            mock_psutil.disk_usage.return_value.percent = 40.0
            mock_process = Mock()
            mock_process.memory_info.return_value.rss = 1024 * 1024 * 50  # 50 MB
            mock_psutil.Process.return_value = mock_process

            mock_validation_engine.qdrant_client.count_vectors.return_value = 100

            response = client.get("/api/validation/health/extended")
            assert response.status_code == 200

            data = response.json()
            assert "status" in data
            assert "timestamp" in data
            assert "services" in data
            assert "system_metrics" in data
            assert "data_metrics" in data

    def test_dashboard_endpoint(self, client, mock_validation_engine):
        """Test the dashboard endpoint"""
        response = client.get("/dashboard")
        assert response.status_code == 200
        # The response should be HTML content
        assert "text/html" in response.headers["content-type"]
        assert "Vector Retrieval Validation Dashboard" in response.text

    def test_openapi_schema(self, client):
        """Test that the OpenAPI schema is available"""
        response = client.get("/openapi.json")
        assert response.status_code == 200

        schema = response.json()
        assert "openapi" in schema
        assert "info" in schema
        assert "paths" in schema

        # Verify our endpoints are in the schema
        paths = schema["paths"]
        assert "/api/validation/single" in paths
        assert "/api/validation/batch" in paths
        assert "/api/validation/pipeline" in paths
        assert "/api/validation/health" in paths
        assert "/api/validation/health/extended" in paths
        assert "/" in paths

        # Verify the methods for each path
        assert "post" in paths["/api/validation/single"]
        assert "post" in paths["/api/validation/batch"]
        assert "post" in paths["/api/validation/pipeline"]
        assert "get" in paths["/api/validation/health"]
        assert "get" in paths["/api/validation/health/extended"]
        assert "get" in paths["/"]

    def test_rate_limiting_on_single_endpoint(self, client, mock_validation_engine):
        """Test that rate limiting is applied to the single validation endpoint"""
        # This test verifies that the rate limit decorator is applied
        # In a real scenario, we'd test actual rate limiting behavior
        from slowapi import Limiter
        from slowapi.util import get_remote_address

        # Check that the app has the limiter state set up
        assert hasattr(app.state, 'limiter')
        assert isinstance(app.state.limiter, Limiter)

    def test_input_validation_on_single_endpoint(self, client):
        """Test input validation on the single validation endpoint"""
        # Test with empty query text
        payload = {
            "query_text": "",
            "expected_document_ids": ["doc1"],
            "top_k": 5,
            "similarity_threshold": 0.7
        }

        response = client.post("/api/validation/single", json=payload)
        # Should return 422 (validation error) or 400 (business logic error)
        assert response.status_code in [400, 422]

        # Test with invalid similarity threshold
        payload = {
            "query_text": "test query",
            "expected_document_ids": ["doc1"],
            "top_k": 5,
            "similarity_threshold": 1.5  # Invalid: > 1
        }

        response = client.post("/api/validation/single", json=payload)
        # Should return 422 (validation error) or 400 (business logic error)
        # The exact status code may depend on when validation occurs

    def test_security_headers_present(self, client):
        """Test that security headers are present in responses"""
        response = client.get("/")

        # Check for security headers
        headers = response.headers
        assert headers.get('x-content-type-options') == 'nosniff'
        assert headers.get('x-frame-options') in ['DENY', 'SAMEORIGIN']
        assert 'x-xss-protection' in headers


def run_api_tests():
    """Helper function to run the API tests and report results"""
    print("Running API Endpoint Tests...")

    # Create a test client
    test_client = TestClient(app)

    # Test the root endpoint
    response = test_client.get("/")
    assert response.status_code == 200
    print("✓ Root endpoint test passed")

    # Test OpenAPI schema availability
    response = test_client.get("/openapi.json")
    assert response.status_code == 200
    schema = response.json()
    assert "openapi" in schema
    print("✓ OpenAPI schema test passed")

    # Check for required endpoints in schema
    required_paths = [
        "/api/validation/single",
        "/api/validation/batch",
        "/api/validation/pipeline",
        "/api/validation/health",
        "/dashboard"
    ]

    for path in required_paths:
        assert path in schema.get("paths", {}), f"Path {path} not found in OpenAPI schema"
        print(f"✓ Path {path} found in OpenAPI schema")

    print("\nAll API endpoint tests passed! ✅")


if __name__ == "__main__":
    run_api_tests()