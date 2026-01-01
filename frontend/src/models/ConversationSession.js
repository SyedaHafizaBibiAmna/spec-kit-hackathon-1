/**
 * ConversationSession Model
 * Represents a user's ongoing interaction with the chatbot, maintaining context and history across multiple queries
 */

class ConversationSession {
  constructor(data = {}) {
    this.id = data.id || this.generateId();
    this.startTime = data.startTime || new Date().toISOString();
    this.lastInteraction = data.lastInteraction || this.startTime;
    this.isActive = data.isActive !== undefined ? data.isActive : true;
    this.userId = data.userId || null;
    this.history = data.history || [];

    // Validate required fields
    this.validate();
  }

  /**
   * Generate a unique ID for the session
   * @returns {string} Unique identifier
   */
  generateId() {
    return `session_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
  }

  /**
   * Validate the session data
   * @throws {Error} If validation fails
   */
  validate() {
    if (!this.id || typeof this.id !== 'string') {
      throw new Error('ConversationSession validation failed: id must be a string');
    }

    const startTimeDate = new Date(this.startTime);
    const lastInteractionDate = new Date(this.lastInteraction);

    if (isNaN(startTimeDate.getTime())) {
      throw new Error('ConversationSession validation failed: startTime must be a valid date');
    }

    if (isNaN(lastInteractionDate.getTime())) {
      throw new Error('ConversationSession validation failed: lastInteraction must be a valid date');
    }

    if (startTimeDate > lastInteractionDate) {
      throw new Error('ConversationSession validation failed: startTime must be before lastInteraction');
    }

    if (!Array.isArray(this.history)) {
      throw new Error('ConversationSession validation failed: history must be an array');
    }

    return true;
  }

  /**
   * Add a query-response pair to the session history
   * @param {Object} query - The RAGQuery object
   * @param {Object} response - The ChatbotResponse object
   */
  addInteraction(query, response) {
    this.history.push({
      query: query.toJSON ? query.toJSON() : query,
      response: response.toJSON ? response.toJSON() : response,
      timestamp: new Date().toISOString(),
    });

    this.lastInteraction = new Date().toISOString();
  }

  /**
   * Get recent conversation history up to a specified limit
   * @param {number} limit - Maximum number of interactions to return
   * @returns {Array} Recent conversation history
   */
  getRecentHistory(limit = 10) {
    if (this.history.length <= limit) {
      return this.history;
    }
    return this.history.slice(-limit);
  }

  /**
   * Check if the session has expired based on timeout
   * @param {number} timeoutMs - Timeout in milliseconds (default: 30 minutes)
   * @returns {boolean} True if session has expired
   */
  isExpired(timeoutMs = 1800000) { // 30 minutes default
    const lastInteractionDate = new Date(this.lastInteraction);
    const now = new Date();
    return now - lastInteractionDate > timeoutMs;
  }

  /**
   * Deactivate the session
   */
  deactivate() {
    this.isActive = false;
    this.lastInteraction = new Date().toISOString();
  }

  /**
   * Activate the session
   */
  activate() {
    this.isActive = true;
    this.lastInteraction = new Date().toISOString();
  }

  /**
   * Convert to JSON format for API requests
   * @returns {Object} JSON representation
   */
  toJSON() {
    return {
      id: this.id,
      startTime: this.startTime,
      lastInteraction: this.lastInteraction,
      isActive: this.isActive,
      userId: this.userId,
      history: this.history,
    };
  }

  /**
   * Create from API response
   * @param {Object} data - API response data
   * @returns {ConversationSession} New instance
   */
  static fromAPI(data) {
    return new ConversationSession({
      id: data.id,
      startTime: data.startTime,
      lastInteraction: data.lastInteraction,
      isActive: data.isActive,
      userId: data.userId,
      history: data.history,
    });
  }

  /**
   * Get the total number of interactions in this session
   * @returns {number} Number of interactions
   */
  getInteractionCount() {
    return this.history.length;
  }
}

export default ConversationSession;