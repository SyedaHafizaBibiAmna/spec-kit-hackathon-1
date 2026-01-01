# Data Model: Python Dependency Management

## Dependencies

### Core Dependencies
- **qdrant-client**: Client library for interacting with Qdrant vector database
  - Used for storing and retrieving vector embeddings
  - Required for RAG (Retrieval-Augmented Generation) functionality

- **requests**: HTTP library for making web requests
  - Used for fetching website content, sitemaps, and API calls
  - Critical for the website ingestion pipeline

- **beautifulsoup4**: HTML parsing library
  - Used for extracting text content from HTML documents
  - Essential for processing website content

- **cohere**: Client library for Cohere's embedding API
  - Used for generating vector embeddings from text
  - Core component of the RAG pipeline

- **python-dotenv**: Environment variable management
  - Used for loading configuration from .env files
  - Essential for secure configuration management

### Web Framework Dependencies
- **fastapi**: Modern, fast web framework for building APIs
  - Used as the main web framework for the backend
  - Provides high-performance API endpoints

- **uvicorn**: ASGI server for running FastAPI applications
  - Used as the production server for the backend
  - Provides async capabilities

- **pydantic**: Data validation and settings management
  - Used for request/response validation
  - Provides type hints and data models

- **slowapi**: Rate limiting middleware for FastAPI
  - Used for API rate limiting and protection
  - Prevents abuse of the API endpoints

### Testing and Utility Dependencies
- **pytest**: Testing framework
  - Used for running unit and integration tests
  - Provides test discovery and execution

- **numpy**: Numerical computing library
  - Used for mathematical operations and array handling
  - May be used for vector operations

- **pandas**: Data manipulation library
  - Used for data processing and analysis
  - May be used for data transformation tasks