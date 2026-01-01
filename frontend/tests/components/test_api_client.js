/**
 * Tests for API client communication in the RAG Chatbot
 */

// Mock implementation of fetch for testing
global.fetch = jest.fn();

const RAGApiClient = require('../../src/utils/apiClient');

describe('RAGApiClient', () => {
  let apiClient;

  beforeEach(() => {
    // Reset fetch mock
    fetch.mockClear();

    // Create a new instance of the API client for each test
    apiClient = new RAGApiClient({
      baseUrl: 'http://localhost:8000',
      apiKey: 'test-api-key'
    });
  });

  describe('Constructor', () => {
    test('should initialize with provided config', () => {
      const config = {
        baseUrl: 'http://test.com',
        apiKey: 'test-key'
      };

      const client = new RAGApiClient(config);

      expect(client.baseUrl).toBe(config.baseUrl);
      expect(client.apiKey).toBe(config.apiKey);
      expect(client.defaultHeaders['Content-Type']).toBe('application/json');
      expect(client.defaultHeaders['X-API-Key']).toBe(config.apiKey);
    });

    test('should use default values when config not provided', () => {
      process.env.REACT_APP_RAG_API_URL = 'http://default.com';
      process.env.REACT_APP_RAG_API_KEY = 'default-key';

      const client = new RAGApiClient();

      expect(client.baseUrl).toBe('http://default.com');
      expect(client.apiKey).toBe('default-key');

      // Reset environment variables
      delete process.env.REACT_APP_RAG_API_URL;
      delete process.env.REACT_APP_RAG_API_KEY;
    });

    test('should handle missing API key gracefully', () => {
      const client = new RAGApiClient({
        baseUrl: 'http://test.com'
      });

      expect(client.baseUrl).toBe('http://test.com');
      expect(client.apiKey).toBeUndefined();
      expect(client.defaultHeaders['X-API-Key']).toBeUndefined();
    });
  });

  describe('Query method', () => {
    test('should make POST request to query endpoint with correct parameters', async () => {
      const mockResponse = {
        response: 'Test response',
        sources: [],
        sessionId: 'session-123',
        confidence: 0.9
      };

      fetch.mockResolvedValue({
        ok: true,
        json: () => Promise.resolve(mockResponse)
      });

      const queryData = {
        query: 'Test query',
        context: 'Test context',
        sessionId: 'session-123'
      };

      const result = await apiClient.query(queryData);

      expect(fetch).toHaveBeenCalledWith(
        'http://localhost:8000/api/query',
        {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'X-API-Key': 'test-api-key'
          },
          body: JSON.stringify(queryData)
        }
      );

      expect(result).toEqual(mockResponse);
    });

    test('should handle API errors gracefully', async () => {
      const errorMessage = 'API request failed: 500 Internal Server Error';

      fetch.mockResolvedValue({
        ok: false,
        status: 500,
        statusText: 'Internal Server Error'
      });

      const queryData = {
        query: 'Test query'
      };

      await expect(apiClient.query(queryData)).rejects.toThrow(errorMessage);
    });

    test('should handle network errors gracefully', async () => {
      const networkError = new Error('Network error');
      fetch.mockRejectedValue(networkError);

      const queryData = {
        query: 'Test query'
      };

      await expect(apiClient.query(queryData)).rejects.toThrow(networkError);
    });
  });

  describe('Chat method', () => {
    test('should make POST request to chat endpoint with correct parameters', async () => {
      const mockResponse = {
        response: 'Test chat response',
        sources: [],
        sessionId: 'session-123',
        confidence: 0.8
      };

      fetch.mockResolvedValue({
        ok: true,
        json: () => Promise.resolve(mockResponse)
      });

      const chatData = {
        query: 'Test chat query',
        context: 'Test context',
        sessionId: 'session-123',
        history: [
          { role: 'user', content: 'Previous message' }
        ]
      };

      const result = await apiClient.chat(chatData);

      expect(fetch).toHaveBeenCalledWith(
        'http://localhost:8000/api/chat',
        {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'X-API-Key': 'test-api-key'
          },
          body: JSON.stringify(chatData)
        }
      );

      expect(result).toEqual(mockResponse);
    });

    test('should handle chat API errors gracefully', async () => {
      const errorMessage = 'Chat API request failed: 400 Bad Request';

      fetch.mockResolvedValue({
        ok: false,
        status: 400,
        statusText: 'Bad Request'
      });

      const chatData = {
        query: 'Test chat query'
      };

      await expect(apiClient.chat(chatData)).rejects.toThrow(errorMessage);
    });
  });

  describe('Health method', () => {
    test('should make GET request to health endpoint', async () => {
      const mockResponse = {
        status: 'healthy',
        timestamp: '2023-01-01T00:00:00Z',
        services: { rag_backend: 'healthy' }
      };

      fetch.mockResolvedValue({
        ok: true,
        json: () => Promise.resolve(mockResponse)
      });

      const result = await apiClient.health();

      expect(fetch).toHaveBeenCalledWith(
        'http://localhost:8000/api/health',
        {
          method: 'GET',
          headers: {
            'Content-Type': 'application/json',
            'X-API-Key': 'test-api-key'
          }
        }
      );

      expect(result).toEqual(mockResponse);
    });

    test('should handle health check errors gracefully', async () => {
      const errorMessage = 'Health check failed: 503 Service Unavailable';

      fetch.mockResolvedValue({
        ok: false,
        status: 503,
        statusText: 'Service Unavailable'
      });

      await expect(apiClient.health()).rejects.toThrow(errorMessage);
    });
  });

  describe('Headers', () => {
    test('should include API key in headers when provided', () => {
      const client = new RAGApiClient({
        baseUrl: 'http://test.com',
        apiKey: 'test-key'
      });

      expect(client.defaultHeaders['X-API-Key']).toBe('test-key');
    });

    test('should not include API key in headers when not provided', () => {
      const client = new RAGApiClient({
        baseUrl: 'http://test.com'
      });

      expect(client.defaultHeaders['X-API-Key']).toBeUndefined();
    });
  });

  describe('Integration scenarios', () => {
    test('should successfully query, chat, and health check in sequence', async () => {
      // Mock responses for each API call
      const queryResponse = { response: 'Query response', sources: [], sessionId: 'session-1', confidence: 0.9 };
      const chatResponse = { response: 'Chat response', sources: [], sessionId: 'session-1', confidence: 0.8 };
      const healthResponse = { status: 'healthy', timestamp: '2023-01-01T00:00:00Z', services: { rag_backend: 'healthy' } };

      // Setup fetch to return different responses based on the URL
      fetch.mockImplementation((url) => {
        if (url.includes('/api/query')) {
          return Promise.resolve({
            ok: true,
            json: () => Promise.resolve(queryResponse)
          });
        } else if (url.includes('/api/chat')) {
          return Promise.resolve({
            ok: true,
            json: () => Promise.resolve(chatResponse)
          });
        } else if (url.includes('/api/health')) {
          return Promise.resolve({
            ok: true,
            json: () => Promise.resolve(healthResponse)
          });
        }
      });

      // Execute all API calls
      const queryResult = await apiClient.query({ query: 'Test query' });
      const chatResult = await apiClient.chat({ query: 'Test chat' });
      const healthResult = await apiClient.health();

      // Verify all calls were made
      expect(fetch).toHaveBeenCalledTimes(3);

      // Verify results
      expect(queryResult).toEqual(queryResponse);
      expect(chatResult).toEqual(chatResponse);
      expect(healthResult).toEqual(healthResponse);
    });

    test('should handle mixed success and failure scenarios', async () => {
      // Setup fetch to return success for query, failure for chat, and success for health
      fetch.mockImplementation((url) => {
        if (url.includes('/api/query')) {
          return Promise.resolve({
            ok: true,
            json: () => Promise.resolve({ response: 'Success', sources: [], sessionId: 'session-1' })
          });
        } else if (url.includes('/api/chat')) {
          return Promise.resolve({
            ok: false,
            status: 500,
            statusText: 'Internal Server Error'
          });
        } else if (url.includes('/api/health')) {
          return Promise.resolve({
            ok: true,
            json: () => Promise.resolve({ status: 'healthy', timestamp: '2023-01-01T00:00:00Z', services: { rag_backend: 'healthy' } })
          });
        }
      });

      // Query should succeed
      const queryResult = await apiClient.query({ query: 'Test query' });
      expect(queryResult.response).toBe('Success');

      // Chat should fail
      await expect(apiClient.chat({ query: 'Test chat' })).rejects.toThrow('Chat API request failed: 500 Internal Server Error');

      // Health should succeed
      const healthResult = await apiClient.health();
      expect(healthResult.status).toBe('healthy');
    });
  });
});

// Test for error handling and edge cases
describe('RAGApiClient Error Handling', () => {
  test('should handle invalid JSON response', async () => {
    fetch.mockResolvedValue({
      ok: true,
      json: () => {
        throw new Error('Invalid JSON');
      }
    });

    const apiClient = new RAGApiClient({ baseUrl: 'http://test.com' });

    await expect(apiClient.query({ query: 'Test' })).rejects.toThrow('Invalid JSON');
  });

  test('should handle timeout scenarios', async () => {
    // Simulate a timeout by rejecting the fetch promise
    fetch.mockRejectedValue(new Error('Network timeout'));

    const apiClient = new RAGApiClient({ baseUrl: 'http://test.com' });

    await expect(apiClient.query({ query: 'Test' })).rejects.toThrow('Network timeout');
  });
});