/**
 * ChatbotResponse Model
 * Represents the AI-generated answer returned from the RAG system, displayed to the user in the frontend
 */

class ChatbotResponse {
  constructor(data = {}) {
    this.id = data.id || this.generateId();
    this.text = data.text || '';
    this.timestamp = data.timestamp || new Date().toISOString();
    this.queryId = data.queryId || null;
    this.sources = data.sources || [];
    this.confidence = data.confidence !== undefined ? data.confidence : null;
    this.sessionId = data.sessionId || null;

    // Validate required fields
    this.validate();
  }

  /**
   * Generate a unique ID for the response
   * @returns {string} Unique identifier
   */
  generateId() {
    return `response_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
  }

  /**
   * Validate the response data
   * @throws {Error} If validation fails
   */
  validate() {
    if (!this.text || this.text.trim() === '') {
      throw new Error('ChatbotResponse validation failed: text must not be empty');
    }

    if (this.queryId && typeof this.queryId !== 'string') {
      throw new Error('ChatbotResponse validation failed: queryId must be a string');
    }

    if (this.confidence !== null && (typeof this.confidence !== 'number' || this.confidence < 0 || this.confidence > 1)) {
      throw new Error('ChatbotResponse validation failed: confidence must be a number between 0 and 1');
    }

    if (this.sessionId && typeof this.sessionId !== 'string') {
      throw new Error('ChatbotResponse validation failed: sessionId must be a string');
    }

    return true;
  }

  /**
   * Convert to JSON format for API requests
   * @returns {Object} JSON representation
   */
  toJSON() {
    return {
      id: this.id,
      text: this.text,
      timestamp: this.timestamp,
      queryId: this.queryId,
      sources: this.sources,
      confidence: this.confidence,
      sessionId: this.sessionId,
    };
  }

  /**
   * Create from API response
   * @param {Object} data - API response data
   * @returns {ChatbotResponse} New instance
   */
  static fromAPI(data) {
    return new ChatbotResponse({
      id: data.id,
      text: data.response || data.text,
      timestamp: data.timestamp,
      queryId: data.queryId,
      sources: data.sources || [],
      confidence: data.confidence,
      sessionId: data.sessionId,
    });
  }

  /**
   * Get the top source with highest similarity score
   * @returns {Object|null} Top source or null if no sources
   */
  getTopSource() {
    if (!this.sources || this.sources.length === 0) {
      return null;
    }

    return this.sources.reduce((top, source) => {
      if (!top || (source.similarityScore && source.similarityScore > top.similarityScore)) {
        return source;
      }
      return top;
    }, null);
  }
}

export default ChatbotResponse;