"""
Configuration module for vector validation
"""
import os
from typing import Dict, Any


def get_config() -> Dict[str, Any]:
    """
    Get configuration from environment variables
    """
    config = {
        'QDRANT_HOST': os.getenv('QDRANT_HOST', 'localhost'),
        'QDRANT_PORT': int(os.getenv('QDRANT_PORT', '6333')),
        'QDRANT_API_KEY': os.getenv('QDRANT_API_KEY'),
        'QDRANT_COLLECTION_NAME': os.getenv('QDRANT_COLLECTION_NAME', 'book_embeddings'),
        'TOP_K_DEFAULT': int(os.getenv('TOP_K_DEFAULT', '5')),
        'SIMILARITY_THRESHOLD': float(os.getenv('SIMILARITY_THRESHOLD', '0.7')),
        'BATCH_SIZE_DEFAULT': int(os.getenv('BATCH_SIZE_DEFAULT', '10')),
        'TIMEOUT_SECONDS': float(os.getenv('TIMEOUT_SECONDS', '30.0')),
        'LOG_LEVEL': os.getenv('LOG_LEVEL', 'INFO'),
        'CACHE_SIZE_LIMIT': int(os.getenv('CACHE_SIZE_LIMIT', '1000')),  # Added cache size limit
        'MAX_QUERY_LENGTH': int(os.getenv('MAX_QUERY_LENGTH', '10000')),  # Added max query length
        'MAX_CONCURRENT_CONNECTIONS': int(os.getenv('MAX_CONCURRENT_CONNECTIONS', '10')),  # Added connection limit
        'HEALTH_CHECK_INTERVAL': int(os.getenv('HEALTH_CHECK_INTERVAL', '300')),  # Added health check interval (seconds)
        'VALIDATION_RETRY_ATTEMPTS': int(os.getenv('VALIDATION_RETRY_ATTEMPTS', '3')),  # Added retry attempts
        'VALIDATION_RETRY_DELAY': float(os.getenv('VALIDATION_RETRY_DELAY', '1.0'))  # Added retry delay (seconds)
    }

    # Validate the configuration
    validate_config(config)

    return config


def validate_config(config: Dict[str, Any]) -> bool:
    """
    Validate configuration values
    """
    # Check that required values are present and valid
    if not config.get('QDRANT_HOST'):
        raise ValueError("QDRANT_HOST must be specified")

    if config.get('QDRANT_PORT') <= 0 or config.get('QDRANT_PORT') > 65535:
        raise ValueError("QDRANT_PORT must be between 1 and 65535")

    if config.get('TOP_K_DEFAULT') <= 0:
        raise ValueError("TOP_K_DEFAULT must be greater than 0")

    if config.get('SIMILARITY_THRESHOLD') < 0 or config.get('SIMILARITY_THRESHOLD') > 1:
        raise ValueError("SIMILARITY_THRESHOLD must be between 0 and 1")

    if config.get('BATCH_SIZE_DEFAULT') <= 0:
        raise ValueError("BATCH_SIZE_DEFAULT must be greater than 0")

    if config.get('TIMEOUT_SECONDS') <= 0:
        raise ValueError("TIMEOUT_SECONDS must be greater than 0")

    if config.get('CACHE_SIZE_LIMIT') <= 0:
        raise ValueError("CACHE_SIZE_LIMIT must be greater than 0")

    if config.get('MAX_QUERY_LENGTH') <= 0:
        raise ValueError("MAX_QUERY_LENGTH must be greater than 0")

    if config.get('MAX_CONCURRENT_CONNECTIONS') <= 0:
        raise ValueError("MAX_CONCURRENT_CONNECTIONS must be greater than 0")

    if config.get('HEALTH_CHECK_INTERVAL') <= 0:
        raise ValueError("HEALTH_CHECK_INTERVAL must be greater than 0")

    if config.get('VALIDATION_RETRY_ATTEMPTS') < 0:
        raise ValueError("VALIDATION_RETRY_ATTEMPTS must not be negative")

    if config.get('VALIDATION_RETRY_DELAY') <= 0:
        raise ValueError("VALIDATION_RETRY_DELAY must be greater than 0")

    return True


def get_default_config() -> Dict[str, Any]:
    """
    Get default configuration values
    """
    return {
        'QDRANT_HOST': 'localhost',
        'QDRANT_PORT': 6333,
        'QDRANT_API_KEY': None,
        'QDRANT_COLLECTION_NAME': 'book_embeddings',
        'TOP_K_DEFAULT': 5,
        'SIMILARITY_THRESHOLD': 0.7,
        'BATCH_SIZE_DEFAULT': 10,
        'TIMEOUT_SECONDS': 30.0,
        'LOG_LEVEL': 'INFO',
        'CACHE_SIZE_LIMIT': 1000,
        'MAX_QUERY_LENGTH': 10000,
        'MAX_CONCURRENT_CONNECTIONS': 10,
        'HEALTH_CHECK_INTERVAL': 300,
        'VALIDATION_RETRY_ATTEMPTS': 3,
        'VALIDATION_RETRY_DELAY': 1.0
    }


def validate_and_sanitize_input(query_text: str, max_length: int = None) -> str:
    """
    Validate and sanitize input text according to configuration
    """
    config = get_config()
    max_len = max_length or config.get('MAX_QUERY_LENGTH', 10000)

    if not query_text:
        raise ValueError("Query text cannot be empty")

    if len(query_text) > max_len:
        raise ValueError(f"Query text exceeds maximum length of {max_len} characters")

    # Sanitize input to prevent injection attacks
    import re
    sanitized = re.sub(r'[<>"\']', '', query_text)  # Remove potentially dangerous characters

    return sanitized


def validate_document_ids(document_ids: list) -> list:
    """
    Validate document IDs according to configuration constraints
    """
    if not isinstance(document_ids, list):
        raise ValueError("Document IDs must be a list")

    for doc_id in document_ids:
        if not isinstance(doc_id, str):
            raise ValueError(f"Document ID must be a string, got {type(doc_id)}")

        if len(doc_id) > 100:  # Reasonable limit for document IDs
            raise ValueError(f"Document ID exceeds maximum length of 100 characters: {doc_id[:50]}...")

        # Check for potentially dangerous characters
        import re
        if re.search(r'[<>"\']', doc_id):
            raise ValueError(f"Invalid characters in document ID: {doc_id}")

    return document_ids