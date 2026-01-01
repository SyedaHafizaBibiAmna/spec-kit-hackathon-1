import React, { useState, useEffect, useRef } from 'react';
import { useLocation } from '@docusaurus/router';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';

interface Message {
  id: string;
  content: string;
  role: 'user' | 'assistant';
  timestamp: Date;
}

const RAGChatbot: React.FC = () => {
  const [isOpen, setIsOpen] = useState(false);
  const [messages, setMessages] = useState<Message[]>([]);
  const [inputValue, setInputValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const messagesEndRef = useRef<null | HTMLDivElement>(null);
  const location = useLocation();
  const { siteConfig } = useDocusaurusContext();

  // Scroll to bottom of messages
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  // Function to get current page context
  const getCurrentPageContext = () => {
    return {
      url: window.location.href,
      path: location.pathname,
      title: document.title,
      // You could extract more context from the page here
    };
  };

  // Function to send message to backend API
  const sendMessage = async () => {
    if (!inputValue.trim() || isLoading) return;

    const userMessage: Message = {
      id: Date.now().toString(),
      content: inputValue,
      role: 'user',
      timestamp: new Date(),
    };

    // Add user message to chat
    setMessages(prev => [...prev, userMessage]);
    setInputValue('');
    setIsLoading(true);
    setError(null);

    try {
      // Get current page context and convert to string
      const pageContext = getCurrentPageContext();
      const contextString = JSON.stringify(pageContext);

      // Call the backend API
      const response = await fetch('http://localhost:8000/api/query', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'X-API-Key': 'local-dev-key', // Use the local dev API key
        },
        body: JSON.stringify({
          query: inputValue,
          context: contextString,
        }),
      });

      if (!response.ok) {
        throw new Error(`API request failed with status ${response.status}`);
      }

      const data = await response.json();

      const botMessage: Message = {
        id: `bot-${Date.now()}`,
        content: data.response || 'Sorry, I could not process your request.',
        role: 'assistant',
        timestamp: new Date(),
      };

      setMessages(prev => [...prev, botMessage]);
    } catch (err) {
      console.error('Error sending message:', err);
      setError('Failed to get response from the backend. Please check if the backend is running on http://localhost:8000.');

      const errorMessage: Message = {
        id: `error-${Date.now()}`,
        content: 'Sorry, there was an error processing your request. Please try again.',
        role: 'assistant',
        timestamp: new Date(),
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  const toggleChat = () => {
    setIsOpen(!isOpen);
  };

  return (
    <div className="rag-chatbot">
      {/* Chatbot button to open/close */}
      <button
        className={`rag-chatbot-button ${isOpen ? 'open' : ''}`}
        onClick={toggleChat}
        aria-label={isOpen ? "Close chat" : "Open chat"}
      >
        {isOpen ? '×' : '💬'}
      </button>

      {/* Chatbot panel */}
      {isOpen && (
        <div className="rag-chatbot-panel">
          <div className="rag-chatbot-header">
            <h3>Documentation Assistant</h3>
            <p>Ask questions about {siteConfig.title}</p>
          </div>

          <div className="rag-chatbot-messages">
            {messages.length === 0 ? (
              <div className="rag-chatbot-welcome">
                <p>Hello! I'm your documentation assistant.</p>
                <p>Ask me anything about {siteConfig.title} and I'll help you find relevant information.</p>
              </div>
            ) : (
              messages.map((message) => (
                <div
                  key={message.id}
                  className={`rag-chatbot-message ${message.role}`}
                >
                  <div className="rag-chatbot-message-content">
                    {message.content}
                  </div>
                  <div className="rag-chatbot-message-timestamp">
                    {message.timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                  </div>
                </div>
              ))
            )}
            {isLoading && (
              <div className="rag-chatbot-message assistant">
                <div className="rag-chatbot-message-content">
                  <div className="rag-chatbot-typing-indicator">
                    <span></span>
                    <span></span>
                    <span></span>
                  </div>
                </div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>

          {error && (
            <div className="rag-chatbot-error">
              {error}
            </div>
          )}

          <div className="rag-chatbot-input-area">
            <textarea
              value={inputValue}
              onChange={(e) => setInputValue(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder="Ask a question about the documentation..."
              className="rag-chatbot-input"
              rows={2}
            />
            <button
              onClick={sendMessage}
              disabled={isLoading || !inputValue.trim()}
              className="rag-chatbot-send-button"
            >
              Send
            </button>
          </div>
        </div>
      )}

      <style jsx>{`
        .rag-chatbot {
          position: fixed;
          bottom: 20px;
          right: 20px;
          z-index: 1000;
          font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, 'Open Sans', 'Helvetica Neue', sans-serif;
        }

        .rag-chatbot-button {
          width: 60px;
          height: 60px;
          border-radius: 50%;
          background-color: #25c2a0;
          color: white;
          border: none;
          font-size: 24px;
          cursor: pointer;
          display: flex;
          align-items: center;
          justify-content: center;
          box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
          transition: all 0.3s ease;
        }

        .rag-chatbot-button:hover {
          transform: scale(1.05);
          box-shadow: 0 6px 16px rgba(0, 0, 0, 0.2);
        }

        .rag-chatbot-button.open {
          border-radius: 8px 8px 0 0;
        }

        .rag-chatbot-panel {
          width: 380px;
          height: 500px;
          background: white;
          border-radius: 8px;
          box-shadow: 0 8px 30px rgba(0, 0, 0, 0.12);
          display: flex;
          flex-direction: column;
          margin-top: 10px;
          overflow: hidden;
          border: 1px solid #e0e0e0;
        }

        .rag-chatbot-header {
          background: #25c2a0;
          color: white;
          padding: 15px;
          flex-shrink: 0;
        }

        .rag-chatbot-header h3 {
          margin: 0;
          font-size: 16px;
          font-weight: 600;
        }

        .rag-chatbot-header p {
          margin: 5px 0 0 0;
          font-size: 13px;
          opacity: 0.9;
        }

        .rag-chatbot-messages {
          flex: 1;
          overflow-y: auto;
          padding: 15px;
          display: flex;
          flex-direction: column;
          background: #f9f9f9;
        }

        .rag-chatbot-welcome {
          text-align: center;
          color: #666;
          font-style: italic;
          margin: auto;
        }

        .rag-chatbot-message {
          margin-bottom: 15px;
          max-width: 80%;
          display: flex;
          flex-direction: column;
        }

        .rag-chatbot-message.user {
          align-self: flex-end;
          text-align: right;
        }

        .rag-chatbot-message.assistant {
          align-self: flex-start;
        }

        .rag-chatbot-message-content {
          padding: 10px 15px;
          border-radius: 18px;
          font-size: 14px;
          line-height: 1.4;
        }

        .rag-chatbot-message.user .rag-chatbot-message-content {
          background: #25c2a0;
          color: white;
          border-bottom-right-radius: 4px;
        }

        .rag-chatbot-message.assistant .rag-chatbot-message-content {
          background: white;
          color: #333;
          border-bottom-left-radius: 4px;
          box-shadow: 0 1px 2px rgba(0, 0, 0, 0.1);
        }

        .rag-chatbot-message-timestamp {
          font-size: 11px;
          color: #999;
          margin-top: 5px;
          text-align: right;
        }

        .rag-chatbot-typing-indicator {
          display: flex;
          align-items: center;
          padding: 5px 0;
        }

        .rag-chatbot-typing-indicator span {
          height: 8px;
          width: 8px;
          background: #999;
          border-radius: 50%;
          display: inline-block;
          margin: 0 2px;
          animation: typing 1.4s infinite ease-in-out;
        }

        .rag-chatbot-typing-indicator span:nth-child(1) { animation-delay: -0.32s; }
        .rag-chatbot-typing-indicator span:nth-child(2) { animation-delay: -0.16s; }

        @keyframes typing {
          0%, 80%, 100% { transform: scale(0); opacity: 0.5; }
          40% { transform: scale(1); opacity: 1; }
        }

        .rag-chatbot-input-area {
          padding: 15px;
          background: white;
          border-top: 1px solid #e0e0e0;
          display: flex;
          flex-shrink: 0;
        }

        .rag-chatbot-input {
          flex: 1;
          padding: 10px 12px;
          border: 1px solid #ddd;
          border-radius: 18px;
          resize: none;
          font-size: 14px;
          outline: none;
        }

        .rag-chatbot-input:focus {
          border-color: #25c2a0;
        }

        .rag-chatbot-send-button {
          background: #25c2a0;
          color: white;
          border: none;
          border-radius: 18px;
          padding: 10px 16px;
          margin-left: 10px;
          cursor: pointer;
          font-weight: 500;
        }

        .rag-chatbot-send-button:disabled {
          background: #cccccc;
          cursor: not-allowed;
        }

        .rag-chatbot-error {
          background: #ffebee;
          color: #c62828;
          padding: 10px 15px;
          font-size: 13px;
          border-top: 1px solid #ffcdd2;
        }
      `}</style>
    </div>
  );
};

export default RAGChatbot;