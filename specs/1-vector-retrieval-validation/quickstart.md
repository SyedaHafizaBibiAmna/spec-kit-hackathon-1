# Quickstart: Vector Retrieval and Pipeline Validation

## Prerequisites

- Python 3.11+
- Access to Qdrant vector database with embedded book content
- Required Python packages (see requirements.txt)

## Setup

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure Qdrant connection**:
   ```bash
   # Set environment variables
   export QDRANT_HOST=your-qdrant-host
   export QDRANT_PORT=6333
   export QDRANT_API_KEY=your-api-key  # if required
   ```

3. **Verify Qdrant connection**:
   ```bash
   python -c "from backend.src.vector_validation.qdrant_client import QdrantClient; client = QdrantClient(); print('Qdrant connection successful' if client.health_check() else 'Connection failed')"
   ```

## Basic Usage

### Run Single Query Validation

```python
from backend.src.vector_validation.validation_engine import ValidationEngine

# Initialize the validation engine
validator = ValidationEngine()

# Run a validation query
result = validator.validate_single_query(
    query_text="What is the main concept discussed in chapter 1?",
    expected_document_ids=["doc1", "doc2"]
)

print(f"Validation result: {result.status}")
print(f"Precision: {result.validation_metrics['precision']}")
print(f"Latency: {result.execution_time} seconds")
```

### Run Batch Validation

```python
from backend.src.vector_validation.validation_engine import ValidationEngine

validator = ValidationEngine()

# Define validation queries
queries = [
    {"query_text": "What is the main concept discussed in chapter 1?", "expected_ids": ["doc1"]},
    {"query_text": "Explain the process described in chapter 2?", "expected_ids": ["doc2", "doc3"]},
    # Add more queries...
]

# Run batch validation
results = validator.validate_batch_queries(queries, batch_size=10)

# Print summary
summary = validator.calculate_validation_metrics(results)
print(f"Overall precision: {summary['precision']}")
print(f"Average latency: {summary['avg_latency']}")
```

### Run Complete Pipeline Validation

```python
from backend.src.vector_validation.validation_engine import ValidationEngine

validator = ValidationEngine()

# Run comprehensive pipeline validation
validation_report = validator.run_comprehensive_validation(
    num_samples=100,
    top_k=5,
    similarity_threshold=0.7
)

print(f"Pipeline validation completed:")
print(f"- Success rate: {validation_report['success_rate']}")
print(f"- Average precision: {validation_report['avg_precision']}")
print(f"- 95th percentile latency: {validation_report['p95_latency']}")
```

## Configuration

### Environment Variables

- `QDRANT_HOST`: Hostname for Qdrant service
- `QDRANT_PORT`: Port for Qdrant service (default: 6333)
- `QDRANT_API_KEY`: API key for Qdrant (if authentication required)
- `QDRANT_COLLECTION_NAME`: Name of the collection containing embedded book content

### Validation Parameters

- `top_k`: Number of results to retrieve (default: 5)
- `similarity_threshold`: Minimum similarity score for valid results (default: 0.7)
- `batch_size`: Number of queries to process in each batch (default: 10)
- `timeout_seconds`: Maximum time to wait for each query (default: 30)

## Common Validation Scenarios

### 1. Basic Retrieval Test
Verify that the system can retrieve relevant content from Qdrant:

```python
result = validator.test_basic_retrieval("What is machine learning?")
assert result.status == "pass"
assert len(result.retrieved_chunks) > 0
```

### 2. Metadata Integrity Check
Validate that retrieved content has correct metadata:

```python
result = validator.validate_metadata_integrity("sample query")
assert result.metadata_integrity_score >= 0.95
```

### 3. Performance Validation
Measure retrieval performance under load:

```python
perf_result = validator.validate_performance(
    num_queries=100,
    concurrent_users=10
)
assert perf_result.avg_latency < 2.0  # Less than 2 seconds average
assert perf_result.success_rate >= 0.95  # At least 95% success rate
```