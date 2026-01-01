# Vector Retrieval Validation Service

This project implements a validation system for vector retrieval pipelines, enabling AI engineers to validate embedded book content retrieval from Qdrant vector databases before integrating with AI agents.

## Features

- **Vector Retrieval Validation**: Validate that embedded book content can be successfully retrieved from Qdrant with appropriate similarity scores
- **End-to-End Pipeline Validation**: Comprehensive validation of the complete retrieval pipeline from query input to document retrieval
- **Health Monitoring**: Continuous monitoring capabilities to detect issues in the retrieval pipeline
- **Performance Metrics**: Detailed metrics and reporting for pipeline performance
- **API Endpoints**: RESTful API for validation operations
- **Dashboard**: Web-based dashboard for monitoring pipeline health

## Prerequisites

- Python 3.11+
- Qdrant vector database with embedded content
- Access to Qdrant API

## Setup

1. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up environment variables**:
   ```bash
   export QDRANT_HOST=your-qdrant-host
   export QDRANT_PORT=6333
   export QDRANT_API_KEY=your-api-key  # if required
   export QDRANT_COLLECTION_NAME=book_embeddings
   ```

## Configuration

The service can be configured using environment variables:

- `QDRANT_HOST`: Qdrant service hostname (default: localhost)
- `QDRANT_PORT`: Qdrant service port (default: 6333)
- `QDRANT_API_KEY`: Qdrant API key (if authentication required)
- `QDRANT_COLLECTION_NAME`: Name of the collection containing embedded book content (default: book_embeddings)
- `TOP_K_DEFAULT`: Default number of results to retrieve (default: 5)
- `SIMILARITY_THRESHOLD`: Default minimum similarity score (default: 0.7)
- `BATCH_SIZE_DEFAULT`: Default batch size for batch operations (default: 10)
- `TIMEOUT_SECONDS`: Default timeout for operations (default: 30.0)
- `LOG_LEVEL`: Logging level (default: INFO)

## Usage

### Running the Service

```bash
uvicorn src.vector_validation.api:app --host 0.0.0.0 --port 8000
```

### API Endpoints

- `GET /` - Health check
- `POST /api/validation/single` - Validate a single query
- `POST /api/validation/batch` - Validate multiple queries in batch
- `POST /api/validation/pipeline` - Run comprehensive pipeline validation
- `GET /api/validation/health` - Health check for services
- `GET /api/validation/health/extended` - Extended health metrics
- `GET /dashboard` - Health monitoring dashboard

### Example Requests

**Single Validation:**
```json
{
  "query_text": "What is the main concept discussed in chapter 1?",
  "expected_document_ids": ["doc1", "doc2"],
  "top_k": 5,
  "similarity_threshold": 0.7
}
```

**Batch Validation:**
```json
{
  "queries": [
    {
      "query_text": "What is the main concept discussed in chapter 1?",
      "expected_document_ids": ["doc1"],
      "top_k": 5,
      "similarity_threshold": 0.7
    }
  ],
  "batch_size": 10
}
```

## Architecture

The service follows a modular architecture with these main components:

- **Qdrant Client**: Wrapper for interacting with Qdrant vector database
- **Validation Engine**: Core logic for running validation tests
- **Metrics Calculator**: Calculation of validation metrics (precision, recall, F1 score, etc.)
- **API Layer**: FastAPI endpoints for validation operations

## Testing

Run the tests with pytest:

```bash
cd backend
pytest tests/
```

## Development

The service follows these patterns:

- **Data Models**: Defined in `src/vector_validation/models.py` following the specification
- **Validation Logic**: In `src/vector_validation/validation_engine.py`
- **API Endpoints**: In `src/vector_validation/api.py`
- **Qdrant Integration**: In `src/vector_validation/qdrant_client.py`
- **Configuration**: In `src/vector_validation/config.py`

## Metrics and Monitoring

The service provides:

- Real-time health monitoring via the dashboard
- Performance metrics including precision, recall, F1 score, and latency
- Response time tracking
- System resource monitoring
- Validation success rate tracking

## Security

- API keys for Qdrant authentication
- Input validation for all endpoints
- Rate limiting (to be implemented)
- Secure handling of environment variables

## Performance

- Optimized vector search operations
- Batch processing capabilities
- Parallel validation execution
- Memory-efficient processing for large datasets