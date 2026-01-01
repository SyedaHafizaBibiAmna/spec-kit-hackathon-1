"""
Advanced Chat Service for context-aware querying in the RAG system
Handles complex conversation flows, configurable context parameters, and advanced query processing
"""
import asyncio
import logging
from typing import Dict, List, Optional, Any
from pydantic import BaseModel
import os

logger = logging.getLogger(__name__)

class Source(BaseModel):
    id: str
    content: str
    url: str
    title: Optional[str] = None
    similarityScore: Optional[float] = None

class ChatService:
    """
    Service class for handling advanced chat operations with configurable context parameters
    """

    def __init__(self):
        self.vector_db_connected = True  # Mock connection status
        self.model_loaded = True  # Mock model status
        self.api_key = os.getenv("RAG_API_KEY", "default-test-key")

        # Default context configuration parameters
        self.default_context_config = {
            "max_context_length": 5000,
            "context_priority_weight": 0.3,
            "include_current_page": True,
            "include_page_content": True,
            "include_section_context": True,
            "max_sources": 10,
            "min_similarity_score": 0.5,
            "enable_context_fallback": True
        }

        logger.info("Chat Service initialized with configurable context parameters")

    async def process_chat_query(
        self,
        query_text: str,
        context: Optional[Dict[str, Any]] = None,
        session_id: Optional[str] = None,
        history: Optional[List[Dict[str, Any]]] = None,
        config: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Process a chat query with configurable context parameters

        Args:
            query_text: The user's query
            context: Additional context information
            session_id: Session identifier for conversation context
            history: Conversation history
            config: Configuration parameters for context processing

        Returns:
            Dictionary containing response, sources, and metadata
        """
        try:
            # Use provided config or default
            context_config = config or self.default_context_config

            logger.info(f"Processing chat query: '{query_text[:50]}...' with context config: {bool(context_config)}")

            # Validate input
            if not query_text or not query_text.strip():
                raise ValueError("Query text cannot be empty")

            if len(query_text) > 2000:
                raise ValueError("Query exceeds maximum length of 2000 characters")

            # Process context with configurable parameters
            processed_context = await self._process_configurable_context(context, context_config)

            # Retrieve relevant documents considering the processed context
            retrieved_sources = await self._retrieve_relevant_documents(
                query_text,
                processed_context,
                context_config
            )

            # Generate response based on query, context, and history
            response_text = await self._generate_contextual_response(
                query_text,
                retrieved_sources,
                history
            )

            # Calculate confidence score
            confidence = self._calculate_confidence(response_text, retrieved_sources)

            # Create response
            result = {
                "response": response_text,
                "sources": retrieved_sources,
                "session_id": session_id or self._generate_session_id(),
                "confidence": confidence,
                "query": query_text,
                "context": processed_context,
                "context_config": context_config
            }

            logger.info(f"Chat query processed successfully, {len(retrieved_sources)} sources used")
            return result

        except Exception as e:
            logger.error(f"Error processing chat query: {str(e)}")
            raise

    async def _process_configurable_context(
        self,
        context: Optional[Dict[str, Any]],
        config: Dict[str, Any]
    ) -> Optional[Dict[str, Any]]:
        """
        Process context with configurable parameters

        Args:
            context: Raw context information
            config: Configuration parameters for context processing

        Returns:
            Processed context based on configuration
        """
        try:
            if not context:
                return None

            # Apply context processing based on configuration
            processed_context = {}

            # Include current page information if enabled
            if config.get("include_current_page", True):
                current_path = context.get("currentPath", "")
                current_title = context.get("currentPageTitle", "")

                if current_path or current_title:
                    processed_context["currentPage"] = {
                        "path": current_path,
                        "title": current_title
                    }

            # Include page content if enabled
            if config.get("include_page_content", True):
                content_preview = context.get("contentPreview", "")
                if content_preview:
                    # Truncate content based on config
                    max_length = config.get("max_context_length", 5000)
                    truncated_content = content_preview[:max_length]
                    processed_context["contentPreview"] = truncated_content

            # Include section context if enabled
            if config.get("include_section_context", True):
                section_context = context.get("sectionContext", "")
                if section_context:
                    processed_context["sectionContext"] = section_context

            # Add any additional context fields that are not filtered out
            for key, value in context.items():
                if key not in processed_context and key not in [
                    "currentPath", "currentPageTitle", "contentPreview", "sectionContext"
                ]:
                    processed_context[key] = value

            logger.debug(f"Processed context with config: {list(processed_context.keys())}")
            return processed_context if processed_context else None

        except Exception as e:
            logger.error(f"Error processing configurable context: {str(e)}")
            return None

    async def _retrieve_relevant_documents(
        self,
        query: str,
        processed_context: Optional[Dict[str, Any]],
        config: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """
        Retrieve relevant documents considering configurable context parameters

        Args:
            query: The search query
            processed_context: Processed context information
            config: Configuration parameters

        Returns:
            List of relevant documents with metadata
        """
        try:
            # Simulate vector database search
            await asyncio.sleep(0.05)  # Simulate database query time

            # Mock results - in a real implementation, this would call the vector database
            mock_sources = [
                {
                    "id": "doc_1",
                    "content": f"Relevant information about '{query}' in the documentation...",
                    "url": "https://docs.example.com/relevant-topic",
                    "title": "Relevant Topic Documentation",
                    "similarityScore": 0.87
                },
                {
                    "id": "doc_2",
                    "content": f"Additional context for '{query}' with more details...",
                    "url": "https://docs.example.com/related-topic",
                    "title": "Related Topic Guide",
                    "similarityScore": 0.75
                }
            ]

            # Apply context prioritization based on config
            context_priority_weight = config.get("context_priority_weight", 0.3)

            if processed_context:
                # Create context-based source with configurable priority
                context_content_parts = []

                if processed_context.get("currentPage"):
                    page_info = processed_context["currentPage"]
                    if page_info.get("title"):
                        context_content_parts.append(f"Current page: {page_info['title']}")
                    if page_info.get("path"):
                        context_content_parts.append(f"Path: {page_info['path']}")

                if processed_context.get("contentPreview"):
                    preview = processed_context["contentPreview"]
                    context_content_parts.append(f"Content: {preview[:200]}...")

                if processed_context.get("sectionContext"):
                    section = processed_context["sectionContext"]
                    context_content_parts.append(f"Section: {section}")

                if context_content_parts:
                    context_content = " | ".join(context_content_parts)

                    # Calculate priority based on configuration
                    base_priority = 0.90
                    adjusted_priority = base_priority + (context_priority_weight * 0.1)
                    # Ensure priority stays within bounds
                    adjusted_priority = min(max(adjusted_priority, 0.0), 1.0)

                    mock_sources.append({
                        "id": "context_doc",
                        "content": context_content,
                        "url": processed_context.get("url", "https://docs.example.com/current-page"),
                        "title": "Current Page Context",
                        "similarityScore": round(adjusted_priority, 2)
                    })

            # Filter sources based on minimum similarity score if configured
            min_score = config.get("min_similarity_score", 0.0)
            filtered_sources = [source for source in mock_sources if source.get("similarityScore", 0) >= min_score]

            # Limit number of sources if configured
            max_sources = config.get("max_sources", 10)
            limited_sources = filtered_sources[:max_sources]

            # Sort sources by similarity score (highest first)
            limited_sources.sort(key=lambda x: x.get("similarityScore", 0), reverse=True)

            logger.debug(f"Retrieved {len(limited_sources)} documents after applying context config")
            return limited_sources

        except Exception as e:
            logger.error(f"Error retrieving documents: {str(e)}")
            # Return empty list instead of failing completely
            return []

    async def _generate_contextual_response(
        self,
        query: str,
        sources: List[Dict[str, Any]],
        history: Optional[List[Dict[str, Any]]]
    ) -> str:
        """
        Generate a response considering conversation history and context

        Args:
            query: The user's query
            sources: List of relevant documents
            history: Conversation history

        Returns:
            Generated response text
        """
        try:
            # Simulate LLM call - in a real implementation, this would call an LLM API
            await asyncio.sleep(0.1)  # Simulate processing time

            if not sources:
                return f"I couldn't find any relevant documentation for your query about '{query}'. Please try rephrasing your question or check the documentation directly."

            # Create a response based on the query, sources, and history
            response = f"Based on the documentation, here's what I found about '{query}':\n\n"

            for i, source in enumerate(sources[:2]):  # Use top 2 sources
                response += f"• {source['content'][:100]}...\n"

            response += f"\nFor more details, you can check: {sources[0]['url']}"

            # If there's conversation history, acknowledge the context
            if history and len(history) > 0:
                response += f"\n\nThis response considers our previous conversation."

            logger.debug(f"Generated contextual response for query: {query[:30]}...")
            return response

        except Exception as e:
            logger.error(f"Error generating contextual response: {str(e)}")
            raise

    def _calculate_confidence(self, response: str, sources: List[Dict[str, Any]]) -> float:
        """
        Calculate confidence score for the response based on source quality

        Args:
            response: The generated response
            sources: List of sources used to generate the response

        Returns:
            Confidence score between 0 and 1
        """
        try:
            if not sources:
                return 0.1  # Low confidence if no sources

            # Calculate average similarity score
            avg_similarity = sum(source.get('similarityScore', 0) for source in sources) / len(sources)

            # Adjust based on response length and source count
            length_factor = min(len(response) / 100, 1.0)  # Up to 1.0 for longer responses
            source_factor = min(len(sources) / 5, 1.0)  # Up to 1.0 for up to 5 sources

            # Combine factors for final confidence
            confidence = (avg_similarity * 0.6) + (length_factor * 0.2) + (source_factor * 0.2)

            # Ensure confidence is between 0 and 1
            confidence = max(0.0, min(1.0, confidence))

            return round(confidence, 2)

        except Exception as e:
            logger.error(f"Error calculating confidence: {str(e)}")
            return 0.5  # Default medium confidence

    def _generate_session_id(self) -> str:
        """
        Generate a unique session ID

        Returns:
            Unique session identifier
        """
        import uuid
        return f"session_{str(uuid.uuid4())[:8]}"

    def get_default_config(self) -> Dict[str, Any]:
        """
        Get the default context configuration

        Returns:
            Default configuration parameters
        """
        return self.default_context_config.copy()

    async def validate_config(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate and normalize the provided configuration

        Args:
            config: Configuration parameters to validate

        Returns:
            Validated and normalized configuration
        """
        try:
            validated_config = self.default_context_config.copy()

            # Validate and apply each configuration parameter
            for key, default_value in self.default_context_config.items():
                if key in config:
                    value = config[key]

                    # Type validation
                    if type(value) != type(default_value):
                        logger.warning(f"Invalid type for config parameter '{key}', using default value")
                        continue

                    # Range validation for numeric values
                    if isinstance(value, (int, float)):
                        if key == "max_context_length" and value <= 0:
                            logger.warning(f"Invalid value for '{key}', using default value")
                            continue
                        elif key == "context_priority_weight" and (value < 0 or value > 1):
                            logger.warning(f"Invalid value for '{key}', using default value")
                            continue
                        elif key == "min_similarity_score" and (value < 0 or value > 1):
                            logger.warning(f"Invalid value for '{key}', using default value")
                            continue

                    validated_config[key] = value

            return validated_config

        except Exception as e:
            logger.error(f"Error validating config: {str(e)}")
            return self.default_context_config.copy()