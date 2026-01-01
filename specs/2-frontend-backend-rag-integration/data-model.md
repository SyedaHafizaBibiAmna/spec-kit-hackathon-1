# Data Model: Frontend–Backend Integration for RAG Chatbot

## Entity Definitions

### RAGQuery
Represents a user's question submitted to the RAG system through the frontend chatbot interface.

**Fields:**
- `id` (string): Unique identifier for the query
- `text` (string): The actual query text from the user
- `timestamp` (datetime): When the query was submitted
- `sessionId` (string): Reference to the conversation session
- `context` (string): Optional context information (e.g., current page URL)
- `userId` (string): Optional user identifier for tracking

**Relationships:**
- Belongs to a single ConversationSession (via sessionId)
- Associated with one or more ChatbotResponse (as the source of the response)

### ChatbotResponse
Represents the AI-generated answer returned from the RAG system, displayed to the user in the frontend.

**Fields:**
- `id` (string): Unique identifier for the response
- `text` (string): The response text from the RAG system
- `timestamp` (datetime): When the response was generated
- `queryId` (string): Reference to the original RAGQuery
- `sources` (Array<Source>): Array of source documents/references used to generate the response
- `confidence` (number): Confidence score of the response (0-1)
- `sessionId` (string): Reference to the conversation session

**Relationships:**
- Belongs to a single RAGQuery (via queryId)
- Belongs to a single ConversationSession (via sessionId)
- References multiple Source entities

### Source
Represents a document or content chunk that was used as context for generating the response.

**Fields:**
- `id` (string): Unique identifier for the source
- `content` (string): The actual content text that was used
- `documentId` (string): Reference to the original document
- `similarityScore` (number): How relevant this source was to the query (0-1)
- `url` (string): URL where the source content came from
- `title` (string): Title of the source document

**Relationships:**
- Referenced by one or more ChatbotResponse entities

### ConversationSession
Represents a user's ongoing interaction with the chatbot, maintaining context and history across multiple queries.

**Fields:**
- `id` (string): Unique identifier for the session
- `startTime` (datetime): When the session started
- `lastInteraction` (datetime): When the last query/response occurred
- `isActive` (boolean): Whether the session is still active
- `userId` (string): Optional user identifier
- `history` (Array<QueryResponsePair>): The conversation history

**Relationships:**
- Contains many RAGQuery and ChatbotResponse pairs
- Belongs to a single user (via userId, optional)

## Validation Rules

### RAGQuery Validation
- `text` must not be empty
- `text` length must be within reasonable limits (e.g., < 2000 characters)
- `sessionId` must reference an existing ConversationSession
- `timestamp` must be current time

### ChatbotResponse Validation
- `text` must not be empty
- `queryId` must reference an existing RAGQuery
- `confidence` must be between 0 and 1
- `sessionId` must match the session of the associated query

### Source Validation
- `content` must not be empty
- `similarityScore` must be between 0 and 1
- `url` must be a valid URL format

### ConversationSession Validation
- `id` must be unique
- `startTime` must be before `lastInteraction`
- `history` must maintain chronological order

## State Transitions

### ConversationSession States
1. **NEW**: Session created when user first interacts with chatbot
2. **ACTIVE**: Session has ongoing interactions
3. **INACTIVE**: No recent activity, but history preserved
4. **EXPIRED**: Session timed out due to inactivity

### Processing Flow
```
NEW → ACTIVE → INACTIVE → EXPIRED
        ↑                    ↓
        ←------ timeout ------←
```

Each state transition has associated timeouts and cleanup procedures to manage session resources efficiently.