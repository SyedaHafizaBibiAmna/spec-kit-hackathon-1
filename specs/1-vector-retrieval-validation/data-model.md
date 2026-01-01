# Data Model: Vector Retrieval and Pipeline Validation

## Core Entities

### VectorEmbedding
- **id**: string - Unique identifier for the embedding
- **vector**: list[float] - The actual embedding vector data
- **metadata**: dict - Associated metadata (source document, page number, etc.)
- **source_document**: string - Reference to the original document
- **content**: string - The original text content that was embedded
- **created_at**: datetime - Timestamp when the embedding was created

### RetrievedChunk
- **id**: string - Unique identifier for the retrieved chunk
- **content**: string - The text content of the retrieved chunk
- **similarity_score**: float - Similarity score from the vector search
- **source_document**: string - Reference to the source document
- **metadata**: dict - Additional metadata associated with the chunk
- **position**: int - Position of the chunk in the original document

### ValidationQuery
- **id**: string - Unique identifier for the validation query
- **query_text**: string - The original query text
- **expected_results**: list[string] - Expected relevant document IDs or content
- **query_type**: string - Type of query (e.g., factual, conceptual, contextual)
- **created_at**: datetime - When the query was created

### ValidationResult
- **id**: string - Unique identifier for the validation result
- **query_id**: string - Reference to the validation query
- **retrieved_chunks**: list[RetrievedChunk] - Chunks returned by the system
- **similarity_scores**: list[float] - Similarity scores for each retrieved chunk
- **validation_metrics**: dict - Calculated validation metrics
- **execution_time**: float - Time taken to execute the query
- **status**: string - Validation status (pass, fail, partial)
- **timestamp**: datetime - When the validation was executed

### ValidationMetrics
- **precision**: float - Precision of the retrieval results
- **recall**: float - Recall of the retrieval results
- **f1_score**: float - F1 score combining precision and recall
- **mean_reciprocal_rank**: float - Mean reciprocal rank of relevant results
- **latency**: float - Query execution time
- **throughput**: float - Queries per second
- **relevance_score**: float - Overall relevance of retrieved content

## Relationships

- `ValidationQuery` 1 → * `ValidationResult`: One query can have multiple validation results over time
- `ValidationResult` * → * `RetrievedChunk`: A validation result contains multiple retrieved chunks
- `RetrievedChunk` 1 → 1 `VectorEmbedding`: Each retrieved chunk corresponds to a stored embedding

## Validation Rules

- VectorEmbedding:
  - Vector must not be empty
  - ID must be unique
  - Metadata must contain source document reference

- RetrievedChunk:
  - Similarity score must be between 0 and 1
  - Content must not be empty
  - Source document must match a stored embedding

- ValidationQuery:
  - Query text must not be empty
  - Query type must be one of predefined values

- ValidationResult:
  - Must have at least one retrieved chunk
  - Execution time must be positive
  - Status must be one of: pass, fail, partial

- ValidationMetrics:
  - All scores must be between 0 and 1
  - Latency must be positive
  - Throughput must be positive