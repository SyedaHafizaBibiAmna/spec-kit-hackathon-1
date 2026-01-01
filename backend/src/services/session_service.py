"""
Session Service for managing conversation sessions in the RAG system
Handles session creation, storage, retrieval, and cleanup
"""
import asyncio
import logging
from typing import Dict, List, Optional, Any, Union
from datetime import datetime, timedelta
import uuid
import json
from pydantic import BaseModel

logger = logging.getLogger(__name__)

class SessionData(BaseModel):
    """Model for session data"""
    id: str
    created_at: datetime
    last_interaction: datetime
    is_active: bool
    user_id: Optional[str] = None
    history: List[Dict[str, Any]]
    metadata: Optional[Dict[str, Any]] = None

class SessionService:
    """
    Service class for managing conversation sessions
    Uses in-memory storage for demonstration purposes
    In production, this would use Redis, database, or other storage
    """

    def __init__(self, session_timeout: int = 1800):  # 30 minutes default
        self.sessions: Dict[str, SessionData] = {}
        self.session_timeout = timedelta(seconds=session_timeout)
        self.cleanup_task = None
        logger.info(f"Session Service initialized with {session_timeout}s timeout")

    async def create_session(self, user_id: Optional[str] = None, metadata: Optional[Dict[str, Any]] = None) -> SessionData:
        """
        Create a new session

        Args:
            user_id: Optional user identifier
            metadata: Optional session metadata

        Returns:
            Created session data
        """
        try:
            session_id = f"session_{str(uuid.uuid4())}"

            session_data = SessionData(
                id=session_id,
                created_at=datetime.utcnow(),
                last_interaction=datetime.utcnow(),
                is_active=True,
                user_id=user_id,
                history=[],
                metadata=metadata or {}
            )

            self.sessions[session_id] = session_data
            logger.info(f"Created new session: {session_id}")

            return session_data

        except Exception as e:
            logger.error(f"Error creating session: {str(e)}")
            raise

    async def get_session(self, session_id: str) -> Optional[SessionData]:
        """
        Retrieve a session by ID

        Args:
            session_id: The session identifier

        Returns:
            Session data if found, None otherwise
        """
        try:
            session = self.sessions.get(session_id)

            if session:
                # Check if session has expired
                if self._is_expired(session):
                    await self.delete_session(session_id)
                    return None

                # Update last interaction time
                session.last_interaction = datetime.utcnow()
                logger.debug(f"Retrieved session: {session_id}")
                return session

            logger.debug(f"Session not found: {session_id}")
            return None

        except Exception as e:
            logger.error(f"Error retrieving session {session_id}: {str(e)}")
            raise

    async def update_session(self, session_id: str, session_data: SessionData) -> bool:
        """
        Update an existing session

        Args:
            session_id: The session identifier
            session_data: Updated session data

        Returns:
            True if updated successfully, False otherwise
        """
        try:
            if session_id in self.sessions:
                session_data.last_interaction = datetime.utcnow()
                self.sessions[session_id] = session_data
                logger.debug(f"Updated session: {session_id}")
                return True

            logger.warning(f"Attempted to update non-existent session: {session_id}")
            return False

        except Exception as e:
            logger.error(f"Error updating session {session_id}: {str(e)}")
            raise

    async def add_interaction(self, session_id: str, query: str, response: str, sources: List[Dict[str, Any]] = None) -> bool:
        """
        Add a query-response pair to a session's history

        Args:
            session_id: The session identifier
            query: The user's query
            response: The AI's response
            sources: List of sources used to generate the response

        Returns:
            True if interaction added successfully, False otherwise
        """
        try:
            session = await self.get_session(session_id)
            if not session:
                logger.warning(f"Cannot add interaction to non-existent session: {session_id}")
                return False

            interaction = {
                "id": f"interaction_{str(uuid.uuid4())}",
                "timestamp": datetime.utcnow().isoformat(),
                "query": query,
                "response": response,
                "sources": sources or [],
                "type": "query-response"
            }

            session.history.append(interaction)
            session.last_interaction = datetime.utcnow()

            # Limit history size to prevent memory issues
            max_history = 50
            if len(session.history) > max_history:
                session.history = session.history[-max_history:]

            logger.debug(f"Added interaction to session {session_id}, history now has {len(session.history)} items")
            return True

        except Exception as e:
            logger.error(f"Error adding interaction to session {session_id}: {str(e)}")
            raise

    async def delete_session(self, session_id: str) -> bool:
        """
        Delete a session

        Args:
            session_id: The session identifier

        Returns:
            True if deleted successfully, False otherwise
        """
        try:
            if session_id in self.sessions:
                del self.sessions[session_id]
                logger.info(f"Deleted session: {session_id}")
                return True

            logger.debug(f"Attempted to delete non-existent session: {session_id}")
            return False

        except Exception as e:
            logger.error(f"Error deleting session {session_id}: {str(e)}")
            raise

    async def cleanup_expired_sessions(self) -> int:
        """
        Remove expired sessions and return the count of cleaned sessions

        Returns:
            Number of sessions cleaned up
        """
        try:
            current_time = datetime.utcnow()
            expired_sessions = []

            for session_id, session in self.sessions.items():
                if self._is_expired(session):
                    expired_sessions.append(session_id)

            for session_id in expired_sessions:
                del self.sessions[session_id]
                logger.info(f"Cleaned up expired session: {session_id}")

            logger.debug(f"Cleaned up {len(expired_sessions)} expired sessions")
            return len(expired_sessions)

        except Exception as e:
            logger.error(f"Error cleaning up expired sessions: {str(e)}")
            return 0

    def _is_expired(self, session: SessionData) -> bool:
        """
        Check if a session has expired

        Args:
            session: Session data to check

        Returns:
            True if expired, False otherwise
        """
        time_since_interaction = datetime.utcnow() - session.last_interaction
        return time_since_interaction > self.session_timeout

    async def get_session_history(self, session_id: str, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Get recent history from a session

        Args:
            session_id: The session identifier
            limit: Maximum number of interactions to return

        Returns:
            List of recent interactions
        """
        try:
            session = await self.get_session(session_id)
            if not session:
                return []

            # Return the most recent interactions up to the limit
            history = session.history[-limit:] if len(session.history) >= limit else session.history
            logger.debug(f"Retrieved {len(history)} interactions from session {session_id}")
            return history

        except Exception as e:
            logger.error(f"Error getting session history for {session_id}: {str(e)}")
            raise

    async def clear_session_history(self, session_id: str) -> bool:
        """
        Clear the history of a session while keeping the session active

        Args:
            session_id: The session identifier

        Returns:
            True if cleared successfully, False otherwise
        """
        try:
            session = await self.get_session(session_id)
            if not session:
                return False

            session.history = []
            session.last_interaction = datetime.utcnow()
            logger.info(f"Cleared history for session: {session_id}")
            return True

        except Exception as e:
            logger.error(f"Error clearing session history for {session_id}: {str(e)}")
            raise

    async def start_cleanup_task(self):
        """
        Start a background task to periodically clean up expired sessions
        """
        async def cleanup_loop():
            while True:
                try:
                    await asyncio.sleep(self.session_timeout.total_seconds())
                    await self.cleanup_expired_sessions()
                except asyncio.CancelledError:
                    logger.info("Session cleanup task cancelled")
                    break
                except Exception as e:
                    logger.error(f"Error in session cleanup task: {str(e)}")

        self.cleanup_task = asyncio.create_task(cleanup_loop())
        logger.info("Started session cleanup task")

    async def stop_cleanup_task(self):
        """
        Stop the background cleanup task
        """
        if self.cleanup_task:
            self.cleanup_task.cancel()
            try:
                await self.cleanup_task
            except asyncio.CancelledError:
                logger.info("Session cleanup task stopped")