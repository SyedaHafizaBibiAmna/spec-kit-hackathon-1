# Quickstart: Frontend–Backend Integration for RAG Chatbot

## Prerequisites

- Node.js 18+ and npm/yarn/pnpm
- Docusaurus project set up
- Running RAG backend service with API access
- API key for the RAG backend (if required)

## Setup

1. **Install frontend dependencies**:
   ```bash
   npm install react react-dom
   # Additional dependencies as needed for the chatbot component
   ```

2. **Add the RAG Chatbot component to your Docusaurus site**:
   ```bash
   # If using a component library
   npm install @your-org/rag-chatbot

   # Or copy the component files directly to your src/components directory
   ```

3. **Configure the API endpoint**:
   Create or update your environment variables:
   ```bash
   # .env file
   REACT_APP_RAG_API_URL=https://your-rag-backend.com/api
   REACT_APP_RAG_API_KEY=your_api_key_here
   ```

## Integration

1. **Integrate the chatbot component** into your Docusaurus layout:
   ```jsx
   // Example for integrating into Docusaurus layout
   import RAGChatbot from './components/RAGChatbot';

   function Layout({children}) {
     return (
       <>
         <main>{children}</main>
         <RAGChatbot
           apiUrl={process.env.REACT_APP_RAG_API_URL}
           apiKey={process.env.REACT_APP_RAG_API_KEY}
         />
       </>
     );
   }
   ```

2. **Configure context awareness** (optional):
   Pass the current page context to enhance responses:
   ```jsx
   <RAGChatbot
     apiUrl={process.env.REACT_APP_RAG_API_URL}
     currentPath={location.pathname}
     currentPageTitle={title}
   />
   ```

## Usage

### Basic Usage
Users can interact with the chatbot widget by:
1. Clicking the chatbot icon to open the interface
2. Typing their question in the input field
3. Receiving contextual responses based on documentation content

### API Direct Usage
If you prefer to use the API directly:
```javascript
import { RAGApiClient } from './utils/apiClient';

const client = new RAGApiClient({
  baseUrl: process.env.REACT_APP_RAG_API_URL,
  apiKey: process.env.REACT_APP_RAG_API_KEY
});

const response = await client.query({
  query: "Your question here",
  context: "Current page URL or content",
  sessionId: "session identifier"
});
```

## Configuration Options

- `apiUrl`: Base URL for the RAG backend API
- `apiKey`: Authentication key for the RAG backend (if required)
- `initialOpen`: Whether the chatbot should start open or closed (default: false)
- `contextAware`: Whether to send page context with queries (default: true)
- `theme`: Theme options for the chatbot UI
- `position`: Position of the chatbot widget (default: bottom-right)

## Environment Variables

- `REACT_APP_RAG_API_URL`: URL of the RAG backend service
- `REACT_APP_RAG_API_KEY`: API key for authenticating requests
- `REACT_APP_CHATBOT_ENABLED`: Enable/disable the chatbot (default: true)
- `REACT_APP_CONTEXT_AWARE`: Enable/disable context-aware queries (default: true)

## Testing the Integration

1. **Verify API connectivity**:
   ```bash
   curl -X GET $REACT_APP_RAG_API_URL/health
   ```

2. **Test a simple query**:
   ```bash
   curl -X POST $REACT_APP_RAG_API_URL/query \
     -H "Content-Type: application/json" \
     -H "X-API-Key: $REACT_APP_RAG_API_KEY" \
     -d '{"query": "What is this documentation about?"}'
   ```

3. **Run frontend tests**:
   ```bash
   npm test
   # Or if using Docusaurus
   npm run test
   ```