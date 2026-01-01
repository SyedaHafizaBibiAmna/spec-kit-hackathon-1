# Data Model: Website Ingestion, Embedding Generation, and Vector Storage

## Entity Definitions

### ContentChunk
Represents a piece of content extracted from a website that will be embedded and stored.

**Fields:**
- `id` (str): Unique identifier for the chunk (UUID or URL-based)
- `content` (str): The actual text content of the chunk
- `url` (str): Source URL where the content was extracted from
- `title` (str): Title of the page where the content originated
- `headings` (List[str]): Headings hierarchy that provide context
- `metadata` (Dict): Additional metadata like word count, content type, etc.
- `created_at` (datetime): Timestamp when the chunk was created
- `source_hash` (str): Hash of the original content for change detection

**Relationships:**
- Belongs to a single Document (via URL)
- Associated with one EmbeddingVector

### EmbeddingVector
Represents the vector representation of content for similarity search.

**Fields:**
- `vector_id` (str): Unique identifier in the vector database
- `vector` (List[float]): The embedding vector (n-dimensional float array)
- `chunk_id` (str): Reference to the original ContentChunk
- `model_name` (str): Name of the embedding model used
- `created_at` (datetime): Timestamp when the embedding was generated

**Relationships:**
- Belongs to a single ContentChunk
- Stored in a VectorCollection

### VectorCollection
Represents a collection in the vector database that groups related embeddings.

**Fields:**
- `name` (str): Name of the collection (e.g., "rag_embeddings")
- `size` (int): Number of vectors in the collection
- `dimension` (int): Dimension of the embedding vectors
- `created_at` (datetime): Timestamp when the collection was created
- `config` (Dict): Collection configuration parameters

**Relationships:**
- Contains many EmbeddingVectors

## Validation Rules

### ContentChunk Validation
- `content` must not be empty
- `url` must be a valid URL format
- `content` length must be within embedding model limits (typically < 4096 tokens)
- `created_at` must be current timestamp

### EmbeddingVector Validation
- `vector` must have consistent dimensionality across collection
- `vector_id` must be unique within the collection
- `chunk_id` must reference an existing ContentChunk

### VectorCollection Validation
- `name` must follow vector database naming conventions
- `dimension` must match the embedding model output dimension
- Collection must not exceed size limits for the tier

## State Transitions

### ContentChunk States
1. **EXTRACTED**: Content has been scraped from URL
2. **CLEANED**: Content has been cleaned and preprocessed
3. **CHUNKED**: Content has been split into appropriate chunks
4. **EMBEDDED**: Embedding has been generated
5. **STORED**: Vector has been saved to database

### Processing Flow
```
EXTRACTED → CLEAND → CHUNKED → EMBEDDED → STORED
```

Each state transition requires validation of the previous state and data integrity checks.