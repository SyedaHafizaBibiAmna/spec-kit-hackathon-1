import React from 'react';

/**
 * Message Component
 * Displays an individual message in the chat conversation
 */
const Message = ({ message }) => {
  if (!message) {
    return null;
  }

  const { sender, text, sources, confidence, isError } = message;

  // Determine CSS classes based on message properties
  const messageClass = `rag-chat-message rag-chat-message-${sender} ${isError ? 'rag-chat-message-error' : ''}`;
  const bubbleClass = `rag-chat-bubble rag-chat-bubble-${sender} ${isError ? 'rag-chat-bubble-error' : ''}`;

  return (
    <div className={messageClass}>
      <div className={bubbleClass}>
        <p className="rag-chat-text">{text}</p>

        {/* Display sources if available (for assistant messages) */}
        {sender === 'assistant' && sources && sources.length > 0 && (
          <div className="rag-chat-sources">
            <h4>Sources:</h4>
            <ul>
              {sources.slice(0, 3).map((source, index) => (
                <li key={source.id || `source-${index}`}>
                  <a href={source.url} target="_blank" rel="noopener noreferrer">
                    {source.title || `Source ${index + 1}`}
                  </a>
                  {source.similarityScore !== undefined && (
                    <span className="rag-chat-similarity-score">
                      (Relevance: {(source.similarityScore * 100).toFixed(1)}%)
                    </span>
                  )}
                </li>
              ))}
            </ul>
          </div>
        )}

        {/* Display confidence if available (for assistant messages) */}
        {sender === 'assistant' && confidence !== null && confidence !== undefined && (
          <div className="rag-chat-confidence">
            Confidence: {(confidence * 100).toFixed(1)}%
          </div>
        )}
      </div>
    </div>
  );
};

export default Message;