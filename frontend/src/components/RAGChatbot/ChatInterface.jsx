import React, { useState } from 'react';
import Message from './Message';

/**
 * Chat Interface Component
 * Provides the user interface for the chatbot conversation
 */
const ChatInterface = ({
  messages = [],
  onSendMessage,
  isLoading = false,
  error = null,
  onClearConversation
}) => {
  const [inputValue, setInputValue] = useState('');

  const handleSubmit = (e) => {
    e.preventDefault();
    if (inputValue.trim() && onSendMessage && !isLoading) {
      onSendMessage(inputValue.trim());
      setInputValue('');
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit(e);
    }
  };

  return (
    <div className="rag-chat-interface">
      {/* Messages container */}
      <div className="rag-chat-messages">
        {messages.length === 0 ? (
          <div className="rag-chat-welcome">
            <p>Hello! I'm your documentation assistant. Ask me anything about this documentation.</p>
          </div>
        ) : (
          messages.map((message) => (
            <Message key={message.id} message={message} />
          ))
        )}

        {isLoading && (
          <div className="rag-chat-message rag-chat-message-assistant">
            <div className="rag-chat-bubble rag-chat-bubble-assistant">
              <div className="rag-chat-typing-indicator">
                <span></span>
                <span></span>
                <span></span>
              </div>
            </div>
          </div>
        )}

        {error && (
          <div className="rag-chat-message rag-chat-message-error">
            <div className="rag-chat-bubble rag-chat-bubble-error">
              <p>{error}</p>
            </div>
          </div>
        )}
      </div>

      {/* Input area */}
      <form className="rag-chat-input-form" onSubmit={handleSubmit}>
        <div className="rag-chat-input-container">
          <textarea
            className="rag-chat-input"
            value={inputValue}
            onChange={(e) => setInputValue(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Ask a question about the documentation..."
            disabled={isLoading}
            rows={1}
            aria-label="Type your message"
          />
          <button
            type="submit"
            className="rag-chat-send-button"
            disabled={isLoading || !inputValue.trim()}
            aria-label="Send message"
          >
            {isLoading ? 'Sending...' : 'Send'}
          </button>
        </div>
        <div className="rag-chat-input-controls">
          <button
            type="button"
            className="rag-chat-clear-button"
            onClick={onClearConversation}
            disabled={messages.length === 0}
            aria-label="Clear conversation"
          >
            Clear
          </button>
        </div>
      </form>
    </div>
  );
};

export default ChatInterface;