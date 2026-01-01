/**
 * Tests for RAG Chatbot Component
 * Basic tests for the chatbot functionality
 */

// Mock React and other dependencies
const React = require('react');
const { render, screen, fireEvent, waitFor } = require('@testing-library/react');
const '@testing-library/jest-dom';

// Mock the API client
jest.mock('../../src/utils/apiClient', () => {
  return jest.fn().mockImplementation(() => {
    return {
      query: jest.fn().mockResolvedValue({
        response: 'Test response from RAG system',
        sources: [
          {
            id: 'source1',
            content: 'Test source content',
            url: 'https://example.com',
            title: 'Test Source',
            similarityScore: 0.85
          }
        ],
        sessionId: 'test-session-123',
        confidence: 0.92
      }),
      health: jest.fn().mockResolvedValue({
        status: 'healthy',
        timestamp: new Date().toISOString()
      })
    };
  });
});

// Import the component after mocking dependencies
const RAGChatbot = require('../../src/components/RAGChatbot/Chatbot.jsx').default;

describe('RAGChatbot Component', () => {
  beforeEach(() => {
    jest.clearAllMocks();
  });

  test('renders chatbot component with initial state', () => {
    // Mock props
    const props = {
      initialOpen: true,
      contextAware: true
    };

    render(<RAGChatbot {...props} />);

    // Check if the chatbot header is visible
    expect(screen.getByText('RAG Chatbot')).toBeInTheDocument();

    // Check if the welcome message is displayed
    expect(screen.getByText(/Hello! I'm your documentation assistant/i)).toBeInTheDocument();
  });

  test('toggles chatbot open and closed', () => {
    // Mock props with initial closed state
    const props = {
      initialOpen: false
    };

    render(<RAGChatbot {...props} />);

    // Initially, the chat interface should not be visible
    expect(screen.queryByText('RAG Chatbot')).not.toBeInTheDocument();

    // Click the toggle button to open the chat
    const toggleButton = screen.getByLabelText(/Open chat/i);
    fireEvent.click(toggleButton);

    // Now the chat interface should be visible
    expect(screen.getByText('RAG Chatbot')).toBeInTheDocument();

    // Click the toggle button again to close the chat
    const closeButton = screen.getByLabelText(/Close chat/i);
    fireEvent.click(closeButton);

    // The chat interface should no longer be visible
    expect(screen.queryByText('RAG Chatbot')).not.toBeInTheDocument();
  });

  test('sends a message and receives a response', async () => {
    const props = {
      initialOpen: true,
      apiUrl: 'http://test-api.example.com'
    };

    render(<RAGChatbot {...props} />);

    // Find the input field and enter a message
    const inputField = screen.getByPlaceholderText(/Ask a question about the documentation/i);
    fireEvent.change(inputField, { target: { value: 'Test question' } });

    // Find and click the send button
    const sendButton = screen.getByText('Send');
    fireEvent.click(sendButton);

    // Wait for the response to appear
    await waitFor(() => {
      expect(screen.getByText('Test response from RAG system')).toBeInTheDocument();
    });

    // Verify that the user's message is also in the chat
    expect(screen.getByText('Test question')).toBeInTheDocument();
  });

  test('shows error message when API call fails', async () => {
    // Mock API client to reject
    const MockRAGApiClient = require('../../src/utils/apiClient');
    MockRAGApiClient.mockImplementation(() => {
      return {
        query: jest.fn().mockRejectedValue(new Error('API Error')),
        health: jest.fn().mockResolvedValue({
          status: 'healthy',
          timestamp: new Date().toISOString()
        })
      };
    });

    const props = {
      initialOpen: true
    };

    render(<RAGChatbot {...props} />);

    // Find the input field and enter a message
    const inputField = screen.getByPlaceholderText(/Ask a question about the documentation/i);
    fireEvent.change(inputField, { target: { value: 'Test question' } });

    // Find and click the send button
    const sendButton = screen.getByText('Send');
    fireEvent.click(sendButton);

    // Wait for the error message to appear
    await waitFor(() => {
      expect(screen.getByText(/Failed to get response from the RAG system/i)).toBeInTheDocument();
    });
  });

  test('displays sources with the response', async () => {
    const props = {
      initialOpen: true
    };

    render(<RAGChatbot {...props} />);

    // Find the input field and enter a message
    const inputField = screen.getByPlaceholderText(/Ask a question about the documentation/i);
    fireEvent.change(inputField, { target: { value: 'Test question for sources' } });

    // Find and click the send button
    const sendButton = screen.getByText('Send');
    fireEvent.click(sendButton);

    // Wait for the response to appear with sources
    await waitFor(() => {
      expect(screen.getByText('Test Source')).toBeInTheDocument();
    });

    // Check if the similarity score is displayed
    expect(screen.getByText(/Relevance: 85.0%/)).toBeInTheDocument();
  });

  test('clears conversation when clear button is clicked', async () => {
    const props = {
      initialOpen: true
    };

    render(<RAGChatbot {...props} />);

    // Add a message to the conversation
    const inputField = screen.getByPlaceholderText(/Ask a question about the documentation/i);
    fireEvent.change(inputField, { target: { value: 'Test question' } });
    const sendButton = screen.getByText('Send');
    fireEvent.click(sendButton);

    // Wait for the response
    await waitFor(() => {
      expect(screen.getByText('Test response from RAG system')).toBeInTheDocument();
    });

    // Click the clear conversation button
    const clearButton = screen.getByText('Clear');
    fireEvent.click(clearButton);

    // Verify the conversation is cleared (welcome message should be back)
    expect(screen.getByText(/Hello! I'm your documentation assistant/i)).toBeInTheDocument();
  });

  test('validates message input', () => {
    const props = {
      initialOpen: true
    };

    render(<RAGChatbot {...props} />);

    // Find the input field
    const inputField = screen.getByPlaceholderText(/Ask a question about the documentation/i);

    // Try to send an empty message
    fireEvent.change(inputField, { target: { value: '' } });
    const sendButton = screen.getByText('Send');

    // The send button should be disabled for empty input
    expect(sendButton).toBeDisabled();
  });
});

// Additional utility tests
describe('RAG Chatbot Utilities', () => {
  test('validates query length correctly', () => {
    const { validateQuery } = require('../../src/utils/validation');

    // Valid query
    const validResult = validateQuery('This is a valid query');
    expect(validResult.isValid).toBe(true);

    // Empty query
    const emptyResult = validateQuery('');
    expect(emptyResult.isValid).toBe(false);
    expect(emptyResult.error).toContain('cannot be empty');

    // Too long query
    const longQuery = 'A'.repeat(2001); // Exceeds default max of 2000
    const longResult = validateQuery(longQuery);
    expect(longResult.isValid).toBe(false);
    expect(longResult.error).toContain('exceeds maximum length');
  });
});