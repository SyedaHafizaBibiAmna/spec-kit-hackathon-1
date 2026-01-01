# Data Model: RAG Agent and Backend API Integration

## Core Entities

### RAGQuery
- **id**: string - Unique identifier for the query
- **query_text**: string - The original user query text
- **timestamp**: datetime - When the query was received
- **metadata**: dict - Additional query metadata (user info, session, etc.)

### RetrievedContext
- **id**: string - Unique identifier for the context chunk
- **content**: string - The actual content retrieved from the vector store
- **source_document**: string - Reference to the original document
- **similarity_score**: float - Similarity score from vector search (0.0-1.0)
- **position**: int - Position of the chunk in the original document
- **metadata**: dict - Additional metadata about the source

### AgentResponse
- **id**: string - Unique identifier for the response
- **query_id**: string - Reference to the original query
- **response_text**: string - The agent-generated response
- **retrieved_contexts**: list[RetrievedContext] - Contexts used to generate the response
- **confidence_score**: float - Confidence in the response quality (0.0-1.0)
- **timestamp**: datetime - When the response was generated
- **grounding_validation**: dict - Validation results showing how well response is grounded in context

### GroundingValidation
- **is_valid**: boolean - Whether the response is properly grounded
- **citations**: list[str] - Citations to specific parts of retrieved context
- **accuracy_score**: float - Score representing how accurately response reflects context
- **validation_details**: dict - Detailed information about validation process

## Relationships

- `RAGQuery` 1 → * `AgentResponse`: One query produces one response
- `AgentResponse` * → * `RetrievedContext`: One response uses multiple context chunks
- `AgentResponse` 1 → 1 `GroundingValidation`: One response has one grounding validation

## Validation Rules

- RAGQuery:
  - Query text must not exceed 10,000 characters
  - ID must be unique
  - Timestamp must be current

- RetrievedContext:
  - Content must not be empty
  - Similarity score must be between 0 and 1
  - Source document reference must exist

- AgentResponse:
  - Response text must not be empty
  - Must have at least one retrieved context chunk
  - Confidence score must be between 0 and 1
  - Must have valid grounding validation

- GroundingValidation:
  - Is_valid must be a boolean
  - Accuracy score must be between 0 and 1
  - Citations must reference actual content in retrieved contexts