/**
 * RAGQuery Model
 * Represents a user's question submitted to the RAG system through the frontend chatbot interface
 */

class RAGQuery {
  constructor(data = {}) {
    this.id = data.id || this.generateId();
    this.text = data.text || '';
    this.timestamp = data.timestamp || new Date().toISOString();
    this.sessionId = data.sessionId || null;
    this.context = data.context || null;
    this.userId = data.userId || null;

    // Validate required fields
    this.validate();
  }

  /**
   * Generate a unique ID for the query
   * @returns {string} Unique identifier
   */
  generateId() {
    return `query_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
  }

  /**
   * Validate the query data
   * @throws {Error} If validation fails
   */
  validate() {
    if (!this.text || this.text.trim() === '') {
      throw new Error('RAGQuery validation failed: text must not be empty');
    }

    if (this.text.length > 2000) {
      throw new Error('RAGQuery validation failed: text length exceeds 2000 characters');
    }

    if (this.sessionId && typeof this.sessionId !== 'string') {
      throw new Error('RAGQuery validation failed: sessionId must be a string');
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
      sessionId: this.sessionId,
      context: this.context,
      userId: this.userId,
    };
  }

  /**
   * Create from API response
   * @param {Object} data - API response data
   * @returns {RAGQuery} New instance
   */
  static fromAPI(data) {
    return new RAGQuery({
      id: data.id,
      text: data.query || data.text,
      timestamp: data.timestamp,
      sessionId: data.sessionId,
      context: data.context,
      userId: data.userId,
    });
  }
}

export default RAGQuery;