# RAG Chatbot Frontend

This project contains the frontend implementation for the RAG (Retrieval-Augmented Generation) Chatbot integration with Docusaurus documentation sites.

## Overview

The RAG Chatbot provides a conversational interface that allows users to ask questions about documentation content and receive contextually relevant answers. The system integrates with Docusaurus sites and connects to a backend RAG service to provide accurate, source-grounded responses.

## Features

- **Context-Aware Chatbot**: The chatbot understands the current page context and provides relevant answers
- **Session Management**: Maintains conversation history and context across queries
- **Source Attribution**: Responses include links to source documentation
- **Responsive Design**: Works on desktop and mobile devices
- **Secure Communication**: API communication with authentication

## Architecture

The frontend consists of:

- **Chatbot Component**: Main UI component that can be integrated into Docusaurus layouts
- **API Client**: Handles communication with the backend RAG service
- **Data Models**: Structures for managing queries, responses, and sessions
- **Utilities**: Validation, context extraction, and configuration management

## Installation

1. Install dependencies:
```bash
npm install
```

2. Set up environment variables:
```bash
# Copy the example environment file
cp .env.example .env

# Edit the environment file with your configuration
REACT_APP_RAG_API_URL=https://your-rag-backend.com/api
REACT_APP_RAG_API_KEY=your_api_key_here
```

## Usage

### Integration with Docusaurus

To integrate the chatbot into your Docusaurus site:

1. Install the component in your layout:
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
        currentPath={location.pathname}
        currentPageTitle={title}
      />
    </>
  );
}
```

2. Configure the chatbot behavior:
```jsx
<RAGChatbot
  apiUrl="https://your-rag-backend.com/api"
  apiKey="your-api-key"
  initialOpen={false}           // Whether to start open or closed
  contextAware={true}           // Enable context-aware responses
  currentPath={window.location.pathname}      // Current page path
  currentPageTitle={document.title}          // Current page title
/>
```

### Environment Variables

- `REACT_APP_RAG_API_URL`: URL of the RAG backend service
- `REACT_APP_RAG_API_KEY`: API key for authenticating requests
- `REACT_APP_CHATBOT_ENABLED`: Enable/disable the chatbot (default: true)
- `REACT_APP_CONTEXT_AWARE`: Enable/disable context-aware queries (default: true)
- `REACT_APP_CHATBOT_INITIAL_OPEN`: Whether chatbot starts open (default: false)
- `REACT_APP_CHATBOT_THEME`: Theme options for the chatbot UI
- `REACT_APP_CHATBOT_POSITION`: Position of chatbot widget (default: bottom-right)

## API Communication

The frontend communicates with the backend RAG service through these endpoints:

- `POST /api/query`: Submit a query to the RAG system
- `POST /api/chat`: Submit a chat message with conversation context
- `GET /api/health`: Check the health status of the RAG service

## Data Flow

1. User submits a query through the chatbot interface
2. Frontend extracts page context and validates the query
3. Query is sent to the backend RAG service with context
4. Backend processes the query against documentation vectors
5. Response with sources is returned to the frontend
6. Response is displayed to the user with source attribution

## Security

- API requests are authenticated with API keys
- Input is sanitized to prevent XSS attacks
- Sensitive URL parameters are filtered from context
- Session data is managed securely

## Testing

Run the test suite:
```bash
npm test
```

## Configuration

The system can be configured through:

1. **Environment Variables**: Set at build time
2. **Props**: Passed to the RAGChatbot component
3. **Configuration File**: `src/config/index.js`

## Troubleshooting

- **API Connection Issues**: Verify `REACT_APP_RAG_API_URL` is correct
- **Authentication Errors**: Check that `REACT_APP_RAG_API_KEY` is valid
- **Context Not Working**: Ensure `currentPath` and `currentPageTitle` props are passed
- **UI Issues**: Check browser console for errors

## Development

To run in development mode:
```bash
npm start
```

To build for production:
```bash
npm run build
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License.