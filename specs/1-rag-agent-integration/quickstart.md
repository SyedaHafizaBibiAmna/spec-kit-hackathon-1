# Quickstart: RAG Agent and Backend API Integration

## Prerequisites

- Python 3.11+
- OpenAI API key
- Qdrant vector database with embedded book content
- Required Python packages (see requirements.txt)

## Setup

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up environment variables**:
   ```bash
   export OPENAI_API_KEY=your-openai-api-key
   export QDRANT_HOST=your-qdrant-host
   export QDRANT_PORT=6333
   export QDRANT_API_KEY=your-qdrant-api-key  # if required
   export QDRANT_COLLECTION_NAME=book_embeddings
   ```

3. **Initialize the RAG agent**:
   ```bash
   cd backend
   python -c "from src.rag_agent.agent import initialize_rag_agent; initialize_rag_agent()"
   ```

## Basic Usage

### Running a Simple Query

```python
from backend.src.rag_agent.api_client import RAGAgentClient

# Initialize the client
client = RAGAgentClient()

# Run a simple query
response = client.query("What is the main concept discussed in chapter 1?")

print(f"Response: {response.response}")
print(f"Retrieved contexts: {len(response.retrieved_contexts)}")
print(f"Grounding validation: {response.grounding_validation.is_valid}")
```

### Running Batch Queries

```python
queries = [
    "What is the main concept discussed in chapter 1?",
    "Explain the process described in chapter 2?",
    "What are the key principles mentioned in chapter 3?"
]

responses = client.batch_query(queries)

for i, response in enumerate(responses):
    print(f"Query {i+1}: {response.response}")
```

## API Endpoints

### Query Endpoint

`POST /query`

Request body:
```json
{
  "query": "What are the key concepts in chapter 1?",
  "top_k": 5,
  "similarity_threshold": 0.7
}
```

Response:
```json
{
  "id": "response_1234567890",
  "query_id": "query_1234567890",
  "response": "The main concept discussed in chapter 1 is...",
  "retrieved_contexts": [
    {
      "id": "chunk_1",
      "content": "Chapter 1 introduces the fundamental concepts...",
      "source_document": "chapter1.pdf",
      "similarity_score": 0.92,
      "position": 1,
      "metadata": {"author": "test", "page": 5}
    }
  ],
  "grounding_validation": {
    "is_valid": true,
    "confidence_score": 0.95,
    "citations": ["chunk_1"],
    "validation_details": {}
  },
  "execution_time": 1.234,
  "timestamp": "2025-12-24T02:45:00Z"
}
```

### Health Check Endpoint

`GET /health`

Response:
```json
{
  "status": "healthy",
  "timestamp": "2025-12-24T02:45:00Z",
  "services": {
    "qdrant": {
      "status": "healthy",
      "details": "Connected to Qdrant cluster"
    },
    "openai_api": {
      "status": "healthy",
      "details": "OpenAI API accessible"
    },
    "agent_service": {
      "status": "healthy",
      "details": "RAG agent initialized and ready"
    }
  }
}
```

## Configuration

The service can be configured using environment variables:

- `OPENAI_API_KEY`: OpenAI API key for agent functionality
- `QDRANT_HOST`: Qdrant service hostname (default: localhost)
- `QDRANT_PORT`: Qdrant service port (default: 6333)
- `QDRANT_API_KEY`: Qdrant API key (if authentication required)
- `QDRANT_COLLECTION_NAME`: Name of the collection containing embedded book content (default: book_embeddings)
- `AGENT_MODEL`: OpenAI model to use for the agent (default: gpt-4-turbo)
- `TOP_K_DEFAULT`: Default number of results to retrieve (default: 5)
- `SIMILARITY_THRESHOLD`: Default minimum similarity score (default: 0.7)
- `TIMEOUT_SECONDS`: Default timeout for operations (default: 30.0)
- `LOG_LEVEL`: Logging level (default: INFO)