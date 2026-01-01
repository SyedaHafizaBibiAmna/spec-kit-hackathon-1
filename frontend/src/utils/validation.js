/**
 * Validation utilities for RAG Chatbot Integration
 * Provides common validation functions for data and inputs
 */

/**
 * Validate if a string is a valid URL
 * @param {string} url - URL string to validate
 * @returns {boolean} True if valid URL
 */
export function isValidUrl(url) {
  try {
    new URL(url);
    return true;
  } catch (e) {
    return false;
  }
}

/**
 * Validate query text length and content
 * @param {string} query - Query text to validate
 * @param {number} maxLength - Maximum allowed length (default: 2000)
 * @returns {Object} Validation result with isValid and error message
 */
export function validateQuery(query, maxLength = 2000) {
  if (!query || typeof query !== 'string') {
    return {
      isValid: false,
      error: 'Query must be a non-empty string'
    };
  }

  if (query.trim() === '') {
    return {
      isValid: false,
      error: 'Query cannot be empty'
    };
  }

  if (query.length > maxLength) {
    return {
      isValid: false,
      error: `Query exceeds maximum length of ${maxLength} characters`
    };
  }

  return {
    isValid: true,
    error: null
  };
}

/**
 * Validate confidence score
 * @param {number} confidence - Confidence score to validate (0-1)
 * @returns {Object} Validation result with isValid and error message
 */
export function validateConfidence(confidence) {
  if (confidence === null || confidence === undefined) {
    return {
      isValid: true,
      error: null
    };
  }

  if (typeof confidence !== 'number' || confidence < 0 || confidence > 1) {
    return {
      isValid: false,
      error: 'Confidence must be a number between 0 and 1'
    };
  }

  return {
    isValid: true,
    error: null
  };
}

/**
 * Validate similarity score
 * @param {number} similarityScore - Similarity score to validate (0-1)
 * @returns {Object} Validation result with isValid and error message
 */
export function validateSimilarityScore(similarityScore) {
  if (similarityScore === null || similarityScore === undefined) {
    return {
      isValid: true,
      error: null
    };
  }

  if (typeof similarityScore !== 'number' || similarityScore < 0 || similarityScore > 1) {
    return {
      isValid: false,
      error: 'Similarity score must be a number between 0 and 1'
    };
  }

  return {
    isValid: true,
    error: null
  };
}

/**
 * Validate session ID
 * @param {string} sessionId - Session ID to validate
 * @returns {Object} Validation result with isValid and error message
 */
export function validateSessionId(sessionId) {
  if (!sessionId) {
    return {
      isValid: true, // sessionId is optional
      error: null
    };
  }

  if (typeof sessionId !== 'string' || sessionId.trim() === '') {
    return {
      isValid: false,
      error: 'Session ID must be a non-empty string'
    };
  }

  return {
    isValid: true,
    error: null
  };
}

/**
 * Validate a full query object
 * @param {Object} queryObj - Query object to validate
 * @returns {Object} Validation result with isValid and errors array
 */
export function validateQueryObject(queryObj) {
  const errors = [];

  if (!queryObj) {
    return {
      isValid: false,
      errors: ['Query object cannot be null or undefined']
    };
  }

  // Validate query text
  const queryValidation = validateQuery(queryObj.text);
  if (!queryValidation.isValid) {
    errors.push(queryValidation.error);
  }

  // Validate session ID
  const sessionValidation = validateSessionId(queryObj.sessionId);
  if (!sessionValidation.isValid) {
    errors.push(sessionValidation.error);
  }

  // Validate context if provided
  if (queryObj.context && typeof queryObj.context !== 'string') {
    errors.push('Context must be a string');
  }

  return {
    isValid: errors.length === 0,
    errors
  };
}

/**
 * Validate a response object
 * @param {Object} responseObj - Response object to validate
 * @returns {Object} Validation result with isValid and errors array
 */
export function validateResponseObject(responseObj) {
  const errors = [];

  if (!responseObj) {
    return {
      isValid: false,
      errors: ['Response object cannot be null or undefined']
    };
  }

  if (!responseObj.text || typeof responseObj.text !== 'string' || responseObj.text.trim() === '') {
    errors.push('Response text must be a non-empty string');
  }

  // Validate confidence
  const confidenceValidation = validateConfidence(responseObj.confidence);
  if (!confidenceValidation.isValid) {
    errors.push(confidenceValidation.error);
  }

  // Validate session ID
  const sessionValidation = validateSessionId(responseObj.sessionId);
  if (!sessionValidation.isValid) {
    errors.push(sessionValidation.error);
  }

  // Validate sources if provided
  if (responseObj.sources && !Array.isArray(responseObj.sources)) {
    errors.push('Sources must be an array');
  }

  return {
    isValid: errors.length === 0,
    errors
  };
}

/**
 * Sanitize user input to prevent XSS
 * @param {string} input - Input string to sanitize
 * @returns {string} Sanitized string
 */
export function sanitizeInput(input) {
  if (typeof input !== 'string') {
    return input;
  }

  // Remove potentially dangerous characters
  return input
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#x27;')
    .replace(/\//g, '&#x2F;');
}

/**
 * Validate API response structure
 * @param {Object} response - API response to validate
 * @param {Array} requiredFields - Array of required field names
 * @returns {Object} Validation result with isValid and errors array
 */
export function validateApiResponse(response, requiredFields = []) {
  const errors = [];

  if (!response || typeof response !== 'object') {
    return {
      isValid: false,
      errors: ['Response must be an object']
    };
  }

  for (const field of requiredFields) {
    if (!(field in response)) {
      errors.push(`Missing required field: ${field}`);
    }
  }

  return {
    isValid: errors.length === 0,
    errors
  };
}