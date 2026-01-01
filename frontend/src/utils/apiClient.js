/**
 * API Client for RAG Chatbot Integration
 * Handles communication between frontend and RAG backend service
 */

// Logging utility
const logger = {
  log: (level, message, data = null) => {
    const timestamp = new Date().toISOString();
    const logMessage = `[RAG-API-${level}] ${timestamp}: ${message}`;

    if (data) {
      console.log(logMessage, data);
    } else {
      console.log(logMessage);
    }
  },

  info: (message, data) => logger.log('INFO', message, data),
  warn: (message, data) => logger.log('WARN', message, data),
  error: (message, data) => logger.log('ERROR', message, data),
  debug: (message, data) => {
    if (process.env.NODE_ENV === 'development') {
      logger.log('DEBUG', message, data);
    }
  }
};

class RAGApiClient {
  constructor(config = {}) {
    this.baseUrl = config.baseUrl || process.env.REACT_APP_RAG_API_URL || 'http://localhost:8000';
    this.apiKey = config.apiKey || process.env.REACT_APP_RAG_API_KEY;
    this.defaultHeaders = {
      'Content-Type': 'application/json',
    };

    if (this.apiKey) {
      this.defaultHeaders['X-API-Key'] = this.apiKey;
    }
  }

  /**
   * Submit a query to the RAG system
   * @param {Object} queryData - Query parameters
   * @param {string} queryData.query - The user's query text
   * @param {string} [queryData.context] - Optional context information
   * @param {string} [queryData.sessionId] - Optional session identifier
   * @returns {Promise<Object>} Response from the RAG system
   */
  async query(queryData) {
    try {
      const response = await fetch(`${this.baseUrl}/api/query`, {
        method: 'POST',
        headers: {
          ...this.defaultHeaders,
        },
        body: JSON.stringify(queryData),
      });

      if (!response.ok) {
        throw new Error(`API request failed: ${response.status} ${response.statusText}`);
      }

      return await response.json();
    } catch (error) {
      console.error('Query API error:', error);
      throw error;
    }
  }

  /**
   * Submit a chat message with conversation context
   * @param {Object} chatData - Chat parameters
   * @param {string} chatData.query - The user's message
   * @param {string} [chatData.context] - Optional context information
   * @param {string} [chatData.sessionId] - Session identifier
   * @param {Array} [chatData.history] - Previous conversation history
   * @returns {Promise<Object>} Response from the RAG system
   */
  async chat(chatData) {
    try {
      const response = await fetch(`${this.baseUrl}/api/chat`, {
        method: 'POST',
        headers: {
          ...this.defaultHeaders,
        },
        body: JSON.stringify(chatData),
      });

      if (!response.ok) {
        throw new Error(`Chat API request failed: ${response.status} ${response.statusText}`);
      }

      return await response.json();
    } catch (error) {
      console.error('Chat API error:', error);
      throw error;
    }
  }

  /**
   * Check the health status of the RAG service
   * @returns {Promise<Object>} Health status response
   */
  async health() {
    try {
      const response = await fetch(`${this.baseUrl}/api/health`, {
        method: 'GET',
        headers: {
          ...this.defaultHeaders,
        },
      });

      if (!response.ok) {
        throw new Error(`Health check failed: ${response.status} ${response.statusText}`);
      }

      return await response.json();
    } catch (error) {
      console.error('Health check error:', error);
      throw error;
    }
  }
}

export default RAGApiClient;