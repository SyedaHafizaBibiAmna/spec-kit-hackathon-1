/**
 * Additional unit tests for Message component
 */

// Mock React and other dependencies
const React = require('react');
const { render, screen } = require('@testing-library/react');
const Message = require('../../src/components/RAGChatbot/Message.jsx').default;

describe('Message Component Tests', () => {
  test('should render user message correctly', () => {
    const message = {
      id: '1',
      text: 'Hello, this is a user message',
      sender: 'user',
      timestamp: '2023-01-01T00:00:00Z'
    };

    const { container } = render(<Message message={message} />);

    // Check if message content is displayed
    expect(container.textContent).toContain('Hello, this is a user message');

    // Check if user message class is applied
    expect(container.querySelector('.rag-message-user')).toBeInTheDocument();
  });

  test('should render assistant message correctly', () => {
    const message = {
      id: '2',
      text: 'Hello, this is an assistant message',
      sender: 'assistant',
      timestamp: '2023-01-01T00:00:01Z',
      sources: [
        { id: 'source-1', content: 'Source content', url: 'http://example.com', title: 'Source Title' }
      ],
      confidence: 0.95
    };

    const { container } = render(<Message message={message} />);

    // Check if message content is displayed
    expect(container.textContent).toContain('Hello, this is an assistant message');

    // Check if assistant message class is applied
    expect(container.querySelector('.rag-message-assistant')).toBeInTheDocument();

    // Check if sources are displayed
    expect(container.textContent).toContain('Source Title');
    expect(container.textContent).toContain('http://example.com');
  });

  test('should render system message correctly', () => {
    const message = {
      id: '3',
      text: 'This is a system message',
      sender: 'system',
      timestamp: '2023-01-01T00:00:02Z',
      isError: true
    };

    const { container } = render(<Message message={message} />);

    // Check if message content is displayed
    expect(container.textContent).toContain('This is a system message');

    // Check if system message class is applied
    expect(container.querySelector('.rag-message-system')).toBeInTheDocument();

    // Check if error styling is applied if isError is true
    if (message.isError) {
      expect(container.querySelector('.rag-message-error')).toBeInTheDocument();
    }
  });

  test('should display sources for assistant messages', () => {
    const message = {
      id: '4',
      text: 'Assistant response with sources',
      sender: 'assistant',
      timestamp: '2023-01-01T00:00:03Z',
      sources: [
        { id: 'source-1', content: 'First source content', url: 'http://example1.com', title: 'First Source' },
        { id: 'source-2', content: 'Second source content', url: 'http://example2.com', title: 'Second Source' }
      ]
    };

    const { container } = render(<Message message={message} />);

    // Check if sources are displayed
    expect(container.textContent).toContain('First Source');
    expect(container.textContent).toContain('http://example1.com');
    expect(container.textContent).toContain('Second Source');
    expect(container.textContent).toContain('http://example2.com');
  });

  test('should display confidence score for assistant messages', () => {
    const message = {
      id: '5',
      text: 'Assistant response with confidence',
      sender: 'assistant',
      timestamp: '2023-01-01T00:00:04Z',
      confidence: 0.87
    };

    const { container } = render(<Message message={message} />);

    // Check if confidence score is displayed (might be in a tooltip or special element)
    // The exact display might depend on the component implementation
    expect(container.textContent).toContain('87%'); // If displayed as percentage
  });

  test('should handle message without timestamp', () => {
    const message = {
      id: '6',
      text: 'Message without timestamp',
      sender: 'user'
      // No timestamp
    };

    const { container } = render(<Message message={message} />);

    // Should render without errors even without timestamp
    expect(container.textContent).toContain('Message without timestamp');
  });

  test('should handle message with special characters', () => {
    const message = {
      id: '7',
      text: 'Message with special chars: àáâãäå #special @chars <script>',
      sender: 'assistant',
      timestamp: '2023-01-01T00:00:05Z'
    };

    const { container } = render(<Message message={message} />);

    // Should handle special characters properly (possibly escaped)
    expect(container.textContent).toContain('special');
  });

  test('should handle very long message text', () => {
    const longText = 'A'.repeat(2500); // Longer than typical display length
    const message = {
      id: '8',
      text: longText,
      sender: 'user',
      timestamp: '2023-01-01T00:00:06Z'
    };

    const { container } = render(<Message message={message} />);

    // Should handle long text without errors
    expect(container.textContent.length).toBeGreaterThan(1000); // At least part of it
  });

  test('should display message ID for debugging purposes', () => {
    const message = {
      id: 'debug-123',
      text: 'Debug message',
      sender: 'assistant',
      timestamp: '2023-01-01T00:00:07Z'
    };

    const { container } = render(<Message message={message} />);

    // Check if ID is available in the DOM (might be in data attribute or hidden element)
    expect(container.querySelector('[data-message-id="debug-123"]')).toBeInTheDocument();
  });

  test('should render empty message gracefully', () => {
    const message = {
      id: 'empty-1',
      text: '',
      sender: 'user',
      timestamp: '2023-01-01T00:00:08Z'
    };

    const { container } = render(<Message message={message} />);

    // Should render without errors even with empty text
    expect(container).toBeInTheDocument();
  });
});

// Additional tests for edge cases
describe('Message Component Edge Cases', () => {
  test('should handle null message object', () => {
    // This should not throw an error
    expect(() => {
      render(<Message message={null} />);
    }).not.toThrow();
  });

  test('should handle undefined message object', () => {
    // This should not throw an error
    expect(() => {
      render(<Message message={undefined} />);
    }).not.toThrow();
  });

  test('should handle message with invalid sender', () => {
    const message = {
      id: 'invalid-1',
      text: 'Message with invalid sender',
      sender: 'invalid-sender-type',
      timestamp: '2023-01-01T00:00:09Z'
    };

    const { container } = render(<Message message={message} />);

    // Should handle invalid sender gracefully
    expect(container).toBeInTheDocument();
  });

  test('should handle message with malformed sources', () => {
    const message = {
      id: 'malformed-1',
      text: 'Message with malformed sources',
      sender: 'assistant',
      timestamp: '2023-01-01T00:00:10Z',
      sources: [
        // Malformed source objects
        { id: 'source-1' }, // Missing content, url, title
        { content: 'Content only' }, // Missing id, url, title
        {} // Empty object
      ]
    };

    const { container } = render(<Message message={message} />);

    // Should handle malformed sources gracefully
    expect(container).toBeInTheDocument();
  });

  test('should handle message with invalid confidence score', () => {
    const message = {
      id: 'invalid-confidence',
      text: 'Message with invalid confidence',
      sender: 'assistant',
      timestamp: '2023-01-01T00:00:11Z',
      confidence: -0.5 // Invalid confidence (negative)
    };

    const { container } = render(<Message message={message} />);

    // Should handle invalid confidence gracefully
    expect(container).toBeInTheDocument();
  });

  test('should handle message with very high confidence score', () => {
    const message = {
      id: 'high-confidence',
      text: 'Message with high confidence',
      sender: 'assistant',
      timestamp: '2023-01-01T00:00:12Z',
      confidence: 1.5 // Invalid confidence (too high)
    };

    const { container } = render(<Message message={message} />);

    // Should handle invalid confidence gracefully
    expect(container).toBeInTheDocument();
  });
});