/**
 * Configuration module for RAG Chatbot Integration
 * Centralized configuration management for the frontend application
 */

const config = {
  // API Configuration
  api: {
    baseUrl: process.env.REACT_APP_RAG_API_URL || 'http://localhost:8000',
    apiKey: process.env.REACT_APP_RAG_API_KEY,
    timeout: parseInt(process.env.REACT_APP_API_TIMEOUT) || 30000, // 30 seconds
  },

  // Chatbot Configuration
  chatbot: {
    initialOpen: process.env.REACT_APP_CHATBOT_INITIAL_OPEN === 'true' || false,
    contextAware: process.env.REACT_APP_CONTEXT_AWARE === 'true' || true,
    theme: process.env.REACT_APP_CHATBOT_THEME || 'light',
    position: process.env.REACT_APP_CHATBOT_POSITION || 'bottom-right', // bottom-right, bottom-left, top-right, top-left
  },

  // Session Configuration
  session: {
    timeout: parseInt(process.env.REACT_APP_SESSION_TIMEOUT) || 1800000, // 30 minutes in milliseconds
    storageKey: process.env.REACT_APP_SESSION_STORAGE_KEY || 'rag_chat_session',
  },

  // UI Configuration
  ui: {
    maxMessageLength: parseInt(process.env.REACT_APP_MAX_MESSAGE_LENGTH) || 2000,
    maxHistoryLength: parseInt(process.env.REACT_APP_MAX_HISTORY_LENGTH) || 50,
  },

  // Feature Flags
  features: {
    enabled: process.env.REACT_APP_CHATBOT_ENABLED !== 'false',
    rateLimiting: process.env.REACT_APP_RATE_LIMITING_ENABLED === 'true',
  },
};

export default config;