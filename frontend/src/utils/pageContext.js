/**
 * Page Context Utilities for RAG Chatbot Integration
 * Provides functionality to extract and manage context from the current page
 */

/**
 * Extract context information from the current page
 * @returns {Object} Context information including URL, title, and content
 */
export function extractPageContext() {
  return {
    url: window.location.href,
    pathname: window.location.pathname,
    title: document.title,
    metaDescription: getMetaDescription(),
    headings: extractHeadings(),
    contentPreview: extractContentPreview(),
    timestamp: new Date().toISOString(),
  };
}

/**
 * Get the meta description from the page
 * @returns {string} Meta description content or empty string
 */
function getMetaDescription() {
  const metaTag = document.querySelector('meta[name="description"]');
  return metaTag ? metaTag.getAttribute('content') : '';
}

/**
 * Extract headings from the page content
 * @returns {Array} Array of heading objects with text and level
 */
function extractHeadings() {
  const headings = [];
  const headingSelectors = ['h1', 'h2', 'h3', 'h4', 'h5', 'h6'];

  headingSelectors.forEach(selector => {
    const elements = document.querySelectorAll(selector);
    elements.forEach(element => {
      headings.push({
        level: parseInt(selector.charAt(1)),
        text: element.textContent.trim(),
        id: element.id || null,
      });
    });
  });

  return headings;
}

/**
 * Extract a preview of the page content
 * @returns {string} Content preview text
 */
function extractContentPreview() {
  // Look for main content areas that are likely to contain documentation content
  const contentSelectors = [
    'main',
    'article',
    '.main-content',
    '.content',
    '.doc-content',
    '.markdown',
    '.docs-content',
    '[role="main"]'
  ];

  for (const selector of contentSelectors) {
    const element = document.querySelector(selector);
    if (element) {
      // Get text content and limit to reasonable size
      const text = element.textContent.trim();
      return text.substring(0, 500) + (text.length > 500 ? '...' : '');
    }
  }

  // Fallback: get all body text
  return document.body.textContent.trim().substring(0, 500) + '...';
}

/**
 * Get context-aware query parameters
 * @param {string} query - The original query
 * @param {Object} context - Context information
 * @returns {Object} Enhanced query parameters with context
 */
export function getContextualQueryParams(query, context = null) {
  const baseParams = {
    query: query,
  };

  // Use provided context or extract from current page
  const pageContext = context || extractPageContext();

  // Add context information to query parameters
  if (pageContext) {
    baseParams.context = {
      url: pageContext.url,
      pathname: pageContext.pathname,
      title: pageContext.title,
      headings: pageContext.headings,
      contentPreview: pageContext.contentPreview,
      timestamp: pageContext.timestamp,
    };
  }

  return baseParams;
}

/**
 * Determine if the current page is documentation-related
 * @returns {boolean} True if page appears to be documentation
 */
export function isDocumentationPage() {
  const url = window.location.href.toLowerCase();
  const title = document.title.toLowerCase();

  // Check for common documentation patterns
  const docPatterns = [
    '/docs',
    '/documentation',
    '/guide',
    '/tutorial',
    '/api',
    '/reference',
    '/manual',
    '/help'
  ];

  return docPatterns.some(pattern =>
    url.includes(pattern) || title.includes(pattern.replace('/', ''))
  );
}

/**
 * Get relevant context based on page type
 * @returns {Object} Context information appropriate for the current page
 */
export function getRelevantContext() {
  const baseContext = extractPageContext();

  // Add documentation-specific context if this appears to be a documentation page
  if (isDocumentationPage()) {
    baseContext.pageType = 'documentation';
    baseContext.likelyRelevant = true;
  } else {
    baseContext.pageType = 'other';
    baseContext.likelyRelevant = false;
  }

  return baseContext;
}

/**
 * Sanitize context data to remove sensitive information
 * @param {Object} context - Raw context data
 * @returns {Object} Sanitized context data
 */
export function sanitizeContext(context) {
  if (!context) return null;

  // Remove potential sensitive information
  const sanitized = { ...context };

  // Don't send full URL if it contains sensitive parameters
  if (sanitized.url) {
    try {
      const urlObj = new URL(sanitized.url);
      // Clear sensitive search parameters
      const sensitiveParams = ['token', 'key', 'secret', 'password', 'auth'];
      sensitiveParams.forEach(param => {
        if (urlObj.searchParams.has(param)) {
          urlObj.searchParams.delete(param);
        }
      });
      sanitized.url = urlObj.toString();
    } catch (e) {
      // If URL parsing fails, use original
      console.warn('Could not sanitize URL:', e);
    }
  }

  return sanitized;
}