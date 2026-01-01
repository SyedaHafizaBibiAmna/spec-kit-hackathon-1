/**
 * Source Model
 * Represents a document or content chunk that was used as context for generating the response
 */

class Source {
  constructor(data = {}) {
    this.id = data.id || this.generateId();
    this.content = data.content || '';
    this.documentId = data.documentId || null;
    this.similarityScore = data.similarityScore !== undefined ? data.similarityScore : null;
    this.url = data.url || '';
    this.title = data.title || '';

    // Validate required fields
    this.validate();
  }

  /**
   * Generate a unique ID for the source
   * @returns {string} Unique identifier
   */
  generateId() {
    return `source_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
  }

  /**
   * Validate the source data
   * @throws {Error} If validation fails
   */
  validate() {
    if (!this.content || this.content.trim() === '') {
      throw new Error('Source validation failed: content must not be empty');
    }

    if (this.similarityScore !== null && (typeof this.similarityScore !== 'number' || this.similarityScore < 0 || this.similarityScore > 1)) {
      throw new Error('Source validation failed: similarityScore must be a number between 0 and 1');
    }

    if (this.url && typeof this.url !== 'string') {
      throw new Error('Source validation failed: url must be a string');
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
      content: this.content,
      documentId: this.documentId,
      similarityScore: this.similarityScore,
      url: this.url,
      title: this.title,
    };
  }

  /**
   * Create from API response
   * @param {Object} data - API response data
   * @returns {Source} New instance
   */
  static fromAPI(data) {
    return new Source({
      id: data.id,
      content: data.content,
      documentId: data.documentId,
      similarityScore: data.similarityScore,
      url: data.url,
      title: data.title,
    });
  }

  /**
   * Check if this source is relevant based on similarity score threshold
   * @param {number} threshold - Minimum similarity score (0-1)
   * @returns {boolean} True if source is relevant
   */
  isRelevant(threshold = 0.5) {
    return this.similarityScore !== null && this.similarityScore >= threshold;
  }
}

export default Source;