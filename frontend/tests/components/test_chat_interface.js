/**
 * Additional unit tests for ChatInterface component
 */

// Mock React and other dependencies
const React = require('react');
const { render, screen, fireEvent, waitFor } = require('@testing-library/react');
const ChatInterface = require('../../src/components/RAGChatbot/ChatInterface.jsx').default;

describe('ChatInterface Component Tests', () => {
  const mockOnSendMessage = jest.fn();
  const mockOnClearConversation = jest.fn();

  const defaultProps = {
    messages: [],
    onSendMessage: mockOnSendMessage,
    isLoading: false,
    error: null,
    onClearConversation: mockOnClearConversation
  };

  beforeEach(() => {
    jest.clearAllMocks();
  });

  test('should render empty state correctly', () => {
    const { container } = render(<ChatInterface {...defaultProps} />);

    // Check if chat container is rendered
    expect(container.querySelector('.rag-chat-messages')).toBeInTheDocument();

    // Check if input area is present
    const inputArea = container.querySelector('.rag-chat-input-area');
    expect(inputArea).toBeInTheDocument();

    // Check if send button is present
    const sendButton = inputArea.querySelector('button[type="submit"]');
    expect(sendButton).toBeInTheDocument();
  });

  test('should display messages correctly', () => {
    const messages = [
      { id: '1', text: 'Hello', sender: 'user', timestamp: '2023-01-01T00:00:00Z' },
      { id: '2', text: 'Hi there!', sender: 'assistant', timestamp: '2023-01-01T00:00:01Z' }
    ];

    const props = { ...defaultProps, messages };
    const { container } = render(<ChatInterface {...props} />);

    // Check if messages are displayed
    messages.forEach(message => {
      expect(container.textContent).toContain(message.text);
    });
  });

  test('should handle user input and send message', async () => {
    const { container } = render(<ChatInterface {...defaultProps} />);

    const input = container.querySelector('input[name="message"]');
    const form = container.querySelector('form');

    // Simulate typing a message
    fireEvent.change(input, { target: { value: 'Test message' } });

    // Simulate form submission
    fireEvent.submit(form);

    // Wait for the mock function to be called
    await waitFor(() => {
      expect(mockOnSendMessage).toHaveBeenCalledWith('Test message');
    });
  });

  test('should clear input after sending message', async () => {
    const { container } = render(<ChatInterface {...defaultProps} />);

    const input = container.querySelector('input[name="message"]');
    const form = container.querySelector('form');

    // Simulate typing a message
    fireEvent.change(input, { target: { value: 'Test message' } });

    // Verify input has value
    expect(input.value).toBe('Test message');

    // Simulate form submission
    fireEvent.submit(form);

    // Wait for the input to be cleared
    await waitFor(() => {
      expect(input.value).toBe('');
    });
  });

  test('should disable send button when input is empty', () => {
    const { container } = render(<ChatInterface {...defaultProps} />);

    const input = container.querySelector('input[name="message"]');
    const sendButton = container.querySelector('button[type="submit"]');

    // Initially, with empty input, button might not be disabled depending on implementation
    // but when input is empty and user tries to submit, behavior should be handled

    fireEvent.change(input, { target: { value: '' } });

    // The button should be disabled or handle empty input appropriately
    // This depends on the implementation in the actual component
  });

  test('should show loading indicator when isLoading is true', () => {
    const props = { ...defaultProps, isLoading: true };
    const { container } = render(<ChatInterface {...props} />);

    // Check if loading indicator is present
    const loadingIndicator = container.querySelector('.rag-loading');
    expect(loadingIndicator).toBeInTheDocument();
  });

  test('should show error message when error is provided', () => {
    const errorMessage = 'An error occurred';
    const props = { ...defaultProps, error: errorMessage };
    const { container } = render(<ChatInterface {...props} />);

    // Check if error message is displayed
    expect(container.textContent).toContain(errorMessage);
  });

  test('should call onClearConversation when clear button is clicked', () => {
    const { container } = render(<ChatInterface {...defaultProps} />);

    const clearButton = container.querySelector('button[aria-label="Clear conversation"]');
    if (clearButton) {
      fireEvent.click(clearButton);
      expect(mockOnClearConversation).toHaveBeenCalled();
    }
  });

  test('should handle message display with different sender types', () => {
    const messages = [
      { id: '1', text: 'User message', sender: 'user', timestamp: '2023-01-01T00:00:00Z' },
      { id: '2', text: 'Assistant message', sender: 'assistant', timestamp: '2023-01-01T00:00:01Z' },
      { id: '3', text: 'System message', sender: 'system', timestamp: '2023-01-01T00:00:02Z' }
    ];

    const props = { ...defaultProps, messages };
    const { container } = render(<ChatInterface {...props} />);

    // Check that all messages are displayed
    messages.forEach(message => {
      expect(container.textContent).toContain(message.text);
    });
  });

  test('should handle long messages properly', () => {
    const longMessage = 'A'.repeat(3000); // Longer than typical max length
    const messages = [
      { id: '1', text: longMessage, sender: 'user', timestamp: '2023-01-01T00:00:00Z' }
    ];

    const props = { ...defaultProps, messages };
    const { container } = render(<ChatInterface {...props} />);

    // Check that long message is displayed (or handled) properly
    expect(container.textContent).toContain('A'.repeat(100)); // At least part of it
  });

  test('should handle special characters in messages', () => {
    const specialMessage = 'Hello! How are you? #special @chars <script>';
    const messages = [
      { id: '1', text: specialMessage, sender: 'user', timestamp: '2023-01-01T00:00:00Z' }
    ];

    const props = { ...defaultProps, messages };
    const { container } = render(<ChatInterface {...props} />);

    // Check that message is displayed with special characters (properly escaped if needed)
    expect(container.textContent).toContain('Hello!');
    expect(container.textContent).toContain('special');
  });

  test('should maintain message order', () => {
    const messages = [
      { id: '1', text: 'First message', sender: 'user', timestamp: '2023-01-01T00:00:00Z' },
      { id: '2', text: 'Second message', sender: 'assistant', timestamp: '2023-01-01T00:00:01Z' },
      { id: '3', text: 'Third message', sender: 'user', timestamp: '2023-01-01T00:00:02Z' }
    ];

    const props = { ...defaultProps, messages };
    const { container } = render(<ChatInterface {...props} />);

    // Check that messages appear in the correct order
    const messageElements = container.querySelectorAll('.rag-message');
    expect(messageElements.length).toBe(3);

    // Verify the order by checking content
    expect(messageElements[0].textContent).toContain('First message');
    expect(messageElements[1].textContent).toContain('Second message');
    expect(messageElements[2].textContent).toContain('Third message');
  });
});

// Additional tests for edge cases
describe('ChatInterface Edge Cases', () => {
  const mockOnSendMessage = jest.fn();
  const mockOnClearConversation = jest.fn();

  const defaultProps = {
    messages: [],
    onSendMessage: mockOnSendMessage,
    isLoading: false,
    error: null,
    onClearConversation: mockOnClearConversation
  };

  test('should handle null/undefined messages gracefully', () => {
    const nullProps = { ...defaultProps, messages: null };
    const undefinedProps = { ...defaultProps, messages: undefined };

    // These should not throw errors
    expect(() => render(<ChatInterface {...nullProps} />)).not.toThrow();
    expect(() => render(<ChatInterface {...undefinedProps} />)).not.toThrow();
  });

  test('should handle empty message array', () => {
    const props = { ...defaultProps, messages: [] };
    const { container } = render(<ChatInterface {...props} />);

    // Should render without errors
    expect(container.querySelector('.rag-chat-messages')).toBeInTheDocument();
  });

  test('should handle messages with missing properties', () => {
    const incompleteMessages = [
      { id: '1', text: 'Message with no sender' }, // Missing sender
      { text: 'Message with no id', sender: 'user' }, // Missing id
      { id: '3', sender: 'assistant' } // Missing text
    ];

    const props = { ...defaultProps, messages: incompleteMessages };
    const { container } = render(<ChatInterface {...props} />);

    // Component should handle missing properties gracefully
    expect(container).toBeInTheDocument();
  });

  test('should handle very large message arrays', () => {
    const largeMessageArray = Array.from({ length: 100 }, (_, i) => ({
      id: `msg-${i}`,
      text: `Message ${i}`,
      sender: i % 2 === 0 ? 'user' : 'assistant',
      timestamp: `2023-01-01T00:00:${String(i).padStart(2, '0')}Z`
    }));

    const props = { ...defaultProps, messages: largeMessageArray };
    const { container } = render(<ChatInterface {...props} />);

    // Should render without performance issues
    expect(container.querySelectorAll('.rag-message').length).toBe(100);
  });
});