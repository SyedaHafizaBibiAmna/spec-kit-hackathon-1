import React, { useState, useEffect, useRef } from 'react';
import ChatInterface from './ChatInterface';
import config from '../../config';
import RAGApiClient from '../../utils/apiClient';
import { validateQuery } from '../../utils/validation';
import { getRelevantContext, getContextualQueryParams, sanitizeContext } from '../../utils/pageContext';
import './styles.css';

// Logging utility
const logger = {
  log: (level, message, data = null) => {
    const timestamp = new Date().toISOString();
    const logMessage = `[RAG-CHATBOT-${level}] ${timestamp}: ${message}`;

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

/**
 * RAG Chatbot Component
 * Main component that provides a chatbot interface integrated into documentation pages
 */
const RAGChatbot = ({
  apiUrl = config.api.baseUrl,
  apiKey = config.api.apiKey,
  initialOpen = config.chatbot.initialOpen,
  contextAware = config.chatbot.contextAware,
  currentPath = null,
  currentPageTitle = null
}) => {
  const [isOpen, setIsOpen] = useState(initialOpen);
  const [messages, setMessages] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [sessionId, setSessionId] = useState(null);
  const [error, setError] = useState(null);
  const messagesEndRef = useRef(null);

  // Initialize API client
  const apiClient = new RAGApiClient({ baseUrl: apiUrl, apiKey: apiKey });

  // Scroll to bottom of messages when they change
  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  /**
   * Handle sending a message to the RAG backend
   * @param {string} messageText - The message text to send
   */
  const handleSendMessage = async (messageText) => {
    // Validate the query first
    const validation = validateQuery(messageText);
    if (!validation.isValid) {
      setError(validation.error);
      return;
    }

    // Add user message to the conversation
    const userMessage = {
      id: `msg_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`,
      text: messageText,
      sender: 'user',
      timestamp: new Date().toISOString(),
    };

    setMessages(prev => [...prev, userMessage]);
    setIsLoading(true);
    setError(null);

    try {
      // Prepare the query data
      let queryData = {
        query: messageText,
        sessionId: sessionId,
      };

      // Add context if context-aware mode is enabled
      if (contextAware) {
        // Use the currentPath and currentPageTitle props if provided
        if (currentPath || currentPageTitle) {
          queryData.context = {
            currentPath: currentPath || window.location.pathname,
            currentPageTitle: currentPageTitle || document.title,
            timestamp: new Date().toISOString(),
          };
        } else {
          // Otherwise, extract context from the current page
          const pageContext = getRelevantContext();
          const sanitizedContext = sanitizeContext(pageContext);
          queryData.context = sanitizedContext;
        }
      }

      // Send the query to the backend
      const response = await apiClient.query(queryData);

      // Update session ID if returned
      if (response.sessionId && !sessionId) {
        setSessionId(response.sessionId);
      }

      // Add assistant response to the conversation
      const assistantMessage = {
        id: `msg_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`,
        text: response.response,
        sender: 'assistant',
        timestamp: new Date().toISOString(),
        sources: response.sources || [],
        confidence: response.confidence || null,
      };

      setMessages(prev => [...prev, assistantMessage]);
    } catch (err) {
      console.error('Error sending message:', err);
      setError('Failed to get response from the RAG system. Please try again.');

      // Add error message to the conversation
      const errorMessage = {
        id: `msg_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`,
        text: 'Sorry, I encountered an error processing your request. Please try again.',
        sender: 'system',
        timestamp: new Date().toISOString(),
        isError: true,
      };

      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  /**
   * Toggle the chatbot open/closed state
   */
  const toggleChat = () => {
    setIsOpen(!isOpen);
  };

  /**
   * Clear the current conversation
   */
  const clearConversation = () => {
    setMessages([]);
    setSessionId(null);
    setError(null);
  };

  return (
    <div className={`rag-chatbot ${isOpen ? 'rag-chatbot-open' : 'rag-chatbot-closed'}`}>
      {/* Chatbot toggle button */}
      <button
        className="rag-chatbot-toggle"
        onClick={toggleChat}
        aria-label={isOpen ? 'Close chat' : 'Open chat'}
      >
        {isOpen ? '✕' : '💬'}
      </button>

      {/* Chatbot interface - only render when open */}
      {isOpen && (
        <div className="rag-chatbot-container">
          <div className="rag-chatbot-header">
            <h3>RAG Chatbot</h3>
            <button
              className="rag-chatbot-close"
              onClick={toggleChat}
              aria-label="Close chat"
            >
              ✕
            </button>
          </div>

          <ChatInterface
            messages={messages}
            onSendMessage={handleSendMessage}
            isLoading={isLoading}
            error={error}
            onClearConversation={clearConversation}
          />

          <div ref={messagesEndRef} />
        </div>
      )}
    </div>
  );
};

export default RAGChatbot;