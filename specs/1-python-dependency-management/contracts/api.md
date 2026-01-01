# API Contracts: Python Dependency Management

## RAG Chatbot API

### Query Endpoint
- **Path**: `/api/query`
- **Method**: `POST`
- **Request**: QueryRequest model with query text and optional context
- **Response**: QueryResponse model with AI-generated response and sources
- **Rate Limit**: 10 requests per minute per IP

### Chat Endpoint
- **Path**: `/api/chat`
- **Method**: `POST`
- **Request**: ChatRequest model with query, context, and conversation history
- **Response**: ChatResponse model with response, sources, and follow-up questions
- **Rate Limit**: 8 requests per minute per IP

### Health Check Endpoint
- **Path**: `/api/health`
- **Method**: `GET`
- **Response**: HealthResponse model with service status information
- **Rate Limit**: 30 requests per minute per IP

### Readiness Check Endpoint
- **Path**: `/api/ready`
- **Method**: `GET`
- **Response**: Status indicating if service is ready to accept traffic

### Liveness Check Endpoint
- **Path**: `/api/live`
- **Method**: `GET`
- **Response**: Status indicating if service is running