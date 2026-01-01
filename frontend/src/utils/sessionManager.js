/**
 * Session Management Utilities for RAG Chatbot
 * Handles browser session storage and management
 */

class SessionManager {
  constructor(storageKey = 'rag_chat_session', timeout = 1800000) { // 30 minutes default
    this.storageKey = storageKey;
    this.timeout = timeout; // in milliseconds
  }

  /**
   * Create a new session
   * @returns {Object} Session object with id and metadata
   */
  createSession() {
    const sessionId = this.generateSessionId();
    const sessionData = {
      id: sessionId,
      createdAt: new Date().toISOString(),
      lastActivity: new Date().toISOString(),
      isActive: true,
      history: [],
    };

    this.saveSession(sessionData);
    return sessionData;
  }

  /**
   * Get the current session
   * @returns {Object|null} Session data or null if not found/expired
   */
  getSession() {
    try {
      const sessionData = localStorage.getItem(this.storageKey);
      if (!sessionData) {
        return null;
      }

      const session = JSON.parse(sessionData);

      // Check if session has expired
      if (this.isExpired(session)) {
        this.clearSession();
        return null;
      }

      // Update last activity
      this.updateLastActivity(session.id);
      return session;
    } catch (error) {
      console.error('Error getting session:', error);
      this.clearSession();
      return null;
    }
  }

  /**
   * Save session data to storage
   * @param {Object} sessionData - Session data to save
   */
  saveSession(sessionData) {
    try {
      localStorage.setItem(this.storageKey, JSON.stringify(sessionData));
    } catch (error) {
      console.error('Error saving session:', error);
    }
  }

  /**
   * Update the last activity timestamp for the session
   * @param {string} sessionId - Session ID to update
   */
  updateLastActivity(sessionId) {
    const session = this.getSession();
    if (session && session.id === sessionId) {
      session.lastActivity = new Date().toISOString();
      this.saveSession(session);
    }
  }

  /**
   * Add a message to the session history
   * @param {string} sessionId - Session ID
   * @param {Object} message - Message object to add
   */
  addMessageToHistory(sessionId, message) {
    const session = this.getSession();
    if (session && session.id === sessionId) {
      if (!Array.isArray(session.history)) {
        session.history = [];
      }

      session.history.push({
        ...message,
        timestamp: new Date().toISOString(),
      });

      // Limit history size to prevent storage issues
      const maxHistory = 50;
      if (session.history.length > maxHistory) {
        session.history = session.history.slice(-maxHistory);
      }

      this.saveSession(session);
    }
  }

  /**
   * Get session history
   * @param {string} sessionId - Session ID
   * @returns {Array} Session history
   */
  getHistory(sessionId) {
    const session = this.getSession();
    if (session && session.id === sessionId) {
      return session.history || [];
    }
    return [];
  }

  /**
   * Clear the current session
   */
  clearSession() {
    try {
      localStorage.removeItem(this.storageKey);
    } catch (error) {
      console.error('Error clearing session:', error);
    }
  }

  /**
   * Check if a session has expired
   * @param {Object} session - Session object to check
   * @returns {boolean} True if expired, false otherwise
   */
  isExpired(session) {
    if (!session || !session.lastActivity) {
      return true;
    }

    const lastActivity = new Date(session.lastActivity);
    const now = new Date();
    return (now - lastActivity) > this.timeout;
  }

  /**
   * Generate a unique session ID
   * @returns {string} Unique session identifier
   */
  generateSessionId() {
    return `session_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
  }

  /**
   * Get all sessions (for debugging/management)
   * @returns {Array} Array of session IDs
   */
  getAllSessions() {
    const sessions = [];
    for (let i = 0; i < localStorage.length; i++) {
      const key = localStorage.key(i);
      if (key && key.includes('rag_chat_session')) {
        sessions.push(key);
      }
    }
    return sessions;
  }

  /**
   * Cleanup expired sessions
   */
  cleanupExpiredSessions() {
    // In this implementation, we only manage one session per storage key
    // The main session will be cleaned up automatically when expired
    const session = this.getSession();
    if (!session) {
      // Session was expired and cleared
      return 0;
    }
    return 0; // No expired sessions to clean up in this simple implementation
  }
}

// Create a singleton instance
const sessionManager = new SessionManager();

export default sessionManager;

export { SessionManager };