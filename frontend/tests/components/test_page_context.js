/**
 * Additional unit tests for page context utilities
 */

// Mock DOM environment for testing
const mockDocument = {
  title: 'Test Page Title',
  body: {
    innerText: 'This is a test page with some content to extract context from. The content includes important information about the topic being discussed on this page.'
  }
};

const mockWindow = {
  location: {
    pathname: '/docs/test-page',
    href: 'https://example.com/docs/test-page'
  },
  document: mockDocument
};

// Mock global objects
global.window = mockWindow;
global.document = mockDocument;

const {
  getRelevantContext,
  getContextualQueryParams,
  sanitizeContext
} = require('../../src/utils/pageContext');

describe('Page Context Utilities Tests', () => {
  describe('getRelevantContext', () => {
    test('should extract context from current page', () => {
      const context = getRelevantContext();

      expect(context).toHaveProperty('currentPath');
      expect(context).toHaveProperty('currentPageTitle');
      expect(context).toHaveProperty('contentPreview');

      expect(context.currentPath).toBe('/docs/test-page');
      expect(context.currentPageTitle).toBe('Test Page Title');
      expect(context.contentPreview).toContain('test page with some content');
    });

    test('should handle page with no title', () => {
      const originalTitle = document.title;
      document.title = '';

      const context = getRelevantContext();

      expect(context.currentPageTitle).toBe('');
      document.title = originalTitle; // Restore original
    });

    test('should handle page with no content', () => {
      const originalBody = document.body.innerText;
      document.body.innerText = '';

      const context = getRelevantContext();

      expect(context.contentPreview).toBe('');
      document.body.innerText = originalBody; // Restore original
    });

    test('should extract URL information', () => {
      const context = getRelevantContext();

      expect(context).toHaveProperty('url');
      expect(context.url).toBe('https://example.com/docs/test-page');
    });

    test('should handle special characters in page content', () => {
      const originalTitle = document.title;
      const originalBody = document.body.innerText;

      document.title = 'Page with special chars: àáâãäå';
      document.body.innerText = 'Content with special chars: àáâãäå and symbols: #@$%^&*()';

      const context = getRelevantContext();

      expect(context.currentPageTitle).toContain('àáâãäå');
      expect(context.contentPreview).toContain('àáâãäå');
      expect(context.contentPreview).toContain('#@$%');

      // Restore originals
      document.title = originalTitle;
      document.body.innerText = originalBody;
    });
  });

  describe('getContextualQueryParams', () => {
    test('should return query parameters with context', () => {
      const context = {
        currentPath: '/docs/test',
        currentPageTitle: 'Test Page',
        contentPreview: 'Test content preview'
      };

      const queryParams = getContextualQueryParams('How do I use this?', context);

      expect(queryParams).toHaveProperty('query');
      expect(queryParams).toHaveProperty('context');
      expect(queryParams.query).toBe('How do I use this?');
      expect(queryParams.context).toEqual(context);
    });

    test('should handle query without context', () => {
      const queryParams = getContextualQueryParams('General question', null);

      expect(queryParams).toHaveProperty('query');
      expect(queryParams.query).toBe('General question');
      expect(queryParams.context).toBeNull();
    });

    test('should preserve session ID if provided', () => {
      const context = {
        currentPath: '/docs/test',
        currentPageTitle: 'Test Page'
      };

      const queryParams = getContextualQueryParams(
        'How do I use this?',
        context,
        'session-123'
      );

      expect(queryParams).toHaveProperty('sessionId');
      expect(queryParams.sessionId).toBe('session-123');
      expect(queryParams.context).toEqual(context);
    });
  });

  describe('sanitizeContext', () => {
    test('should sanitize context by removing potentially unsafe properties', () => {
      const unsafeContext = {
        currentPath: '/docs/test',
        currentPageTitle: 'Test Page',
        contentPreview: 'Test content',
        // Potentially unsafe properties
        scriptTag: '<script>alert("xss")</script>',
        htmlContent: '<div onclick="alert()">Click me</div>',
        userInput: 'normal input'
      };

      const sanitized = sanitizeContext(unsafeContext);

      // Safe properties should remain
      expect(sanitized.currentPath).toBe('/docs/test');
      expect(sanitized.currentPageTitle).toBe('Test Page');
      expect(sanitized.contentPreview).toBe('Test content');
      expect(sanitized.userInput).toBe('normal input');

      // Potentially unsafe properties should be removed or sanitized
      expect(sanitized.scriptTag).toBeUndefined();
      expect(sanitized.htmlContent).toBeUndefined();
    });

    test('should handle null or undefined context', () => {
      expect(sanitizeContext(null)).toBeNull();
      expect(sanitizeContext(undefined)).toBeUndefined();
    });

    test('should handle empty context object', () => {
      const emptyContext = {};
      const sanitized = sanitizeContext(emptyContext);

      expect(sanitized).toEqual({});
    });

    test('should preserve safe context properties', () => {
      const safeContext = {
        currentPath: '/docs/safe-page',
        currentPageTitle: 'Safe Page Title',
        contentPreview: 'This is safe content without any HTML',
        timestamp: '2023-01-01T00:00:00Z',
        url: 'https://example.com/docs/safe-page'
      };

      const sanitized = sanitizeContext(safeContext);

      expect(sanitized).toEqual(safeContext);
    });

    test('should sanitize context with mixed safe and unsafe properties', () => {
      const mixedContext = {
        currentPath: '/docs/mixed',
        currentPageTitle: 'Mixed Content Page',
        contentPreview: 'Safe content here',
        // Unsafe properties
        potentiallyMalicious: '<script>document.location="http://evil.com"</script>',
        userComment: '<img src=x onerror=alert("xss")>',
        // Safe properties
        timestamp: '2023-01-01T00:00:00Z',
        isValid: true,
        priority: 1
      };

      const sanitized = sanitizeContext(mixedContext);

      // Safe properties should remain
      expect(sanitized.currentPath).toBe('/docs/mixed');
      expect(sanitized.currentPageTitle).toBe('Mixed Content Page');
      expect(sanitized.contentPreview).toBe('Safe content here');
      expect(sanitized.timestamp).toBe('2023-01-01T00:00:00Z');
      expect(sanitized.isValid).toBe(true);
      expect(sanitized.priority).toBe(1);

      // Unsafe properties should be removed
      expect(sanitized.potentiallyMalicious).toBeUndefined();
      expect(sanitized.userComment).toBeUndefined();
    });
  });

  describe('Integration Tests', () => {
    test('should extract, sanitize, and format context in sequence', () => {
      // Simulate the full flow: extract -> sanitize -> format
      const extractedContext = getRelevantContext();

      expect(extractedContext).toHaveProperty('currentPath');
      expect(extractedContext).toHaveProperty('currentPageTitle');

      const sanitizedContext = sanitizeContext(extractedContext);

      // Sanitized context should have the same safe properties
      expect(sanitizedContext.currentPath).toBe(extractedContext.currentPath);
      expect(sanitizedContext.currentPageTitle).toBe(extractedContext.currentPageTitle);

      // Format for query parameters
      const queryParams = getContextualQueryParams(
        'Test query with context',
        sanitizedContext
      );

      expect(queryParams.query).toBe('Test query with context');
      expect(queryParams.context).toEqual(sanitizedContext);
    });

    test('should handle context extraction with various page states', () => {
      const testCases = [
        {
          name: 'normal page',
          title: 'Normal Page',
          content: 'This is normal page content.',
          expectedPath: '/docs/test-page'
        },
        {
          name: 'page with special chars',
          title: 'Page with àáâãäå',
          content: 'Content with àáâãäå and symbols #@$',
          expectedPath: '/docs/test-page'
        },
        {
          name: 'empty page',
          title: '',
          content: '',
          expectedPath: '/docs/test-page'
        }
      ];

      testCases.forEach(testCase => {
        const originalTitle = document.title;
        const originalBody = document.body.innerText;

        document.title = testCase.title;
        document.body.innerText = testCase.content;

        const context = getRelevantContext();

        expect(context.currentPath).toBe(testCase.expectedPath);
        expect(context.currentPageTitle).toBe(testCase.title);

        document.title = originalTitle;
        document.body.innerText = originalBody;
      });
    });
  });

  describe('Edge Cases', () => {
    test('should handle very long page content', () => {
      const longContent = 'A'.repeat(10000); // 10KB of content
      const originalBody = document.body.innerText;
      document.body.innerText = longContent;

      const context = getRelevantContext();

      expect(context.contentPreview).toContain('A'.repeat(100)); // At least part of it
      expect(context.contentPreview.length).toBeLessThanOrEqual(5000); // Should be limited

      document.body.innerText = originalBody; // Restore
    });

    test('should handle very long page title', () => {
      const longTitle = 'T'.repeat(1000); // Very long title
      const originalTitle = document.title;
      document.title = longTitle;

      const context = getRelevantContext();

      expect(context.currentPageTitle).toContain('T'.repeat(100)); // At least part of it
      expect(context.currentPageTitle.length).toBeLessThanOrEqual(500); // Should be limited

      document.title = originalTitle; // Restore
    });

    test('should handle context with special data types', () => {
      const contextWithSpecialTypes = {
        currentPath: '/docs/test',
        currentPageTitle: 'Test',
        numberValue: 123,
        booleanValue: true,
        arrayValue: [1, 2, 3],
        objectValue: { nested: 'value' }
      };

      const sanitized = sanitizeContext(contextWithSpecialTypes);

      // Non-string, non-basic types might be handled differently
      // depending on the implementation, but basic types should be preserved
      expect(sanitized.currentPath).toBe('/docs/test');
      expect(sanitized.currentPageTitle).toBe('Test');
      expect(sanitized.numberValue).toBe(123);
      expect(sanitized.booleanValue).toBe(true);
    });

    test('should handle malformed URLs gracefully', () => {
      const originalHref = window.location.href;
      window.location.href = 'not-a-url-at-all';

      const context = getRelevantContext();

      // Should handle malformed URLs gracefully
      expect(context).toHaveProperty('url');

      window.location.href = originalHref; // Restore
    });
  });
});

// Additional tests for error handling
describe('Page Context Error Handling', () => {
  test('should handle missing document object', () => {
    const originalDocument = global.document;
    global.document = undefined;

    expect(() => {
      getRelevantContext();
    }).not.toThrow();

    global.document = originalDocument; // Restore
  });

  test('should handle missing window object', () => {
    const originalWindow = global.window;
    global.window = undefined;

    expect(() => {
      getRelevantContext();
    }).not.toThrow();

    global.window = originalWindow; // Restore
  });

  test('should handle missing location object', () => {
    const originalLocation = window.location;
    window.location = undefined;

    expect(() => {
      getRelevantContext();
    }).not.toThrow();

    window.location = originalLocation; // Restore
  });
});