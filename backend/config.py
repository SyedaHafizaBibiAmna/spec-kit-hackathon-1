"""
Configuration Management for Environment-Specific Settings

This module provides configuration management for different deployment environments
(development, staging, production) with environment-specific dependency configurations.
"""

import os
from typing import Optional
import logging
from dotenv import load_dotenv


class Config:
    """Base configuration class with default values."""

    def __init__(self):
        # Load environment variables from .env file
        load_dotenv()

        # Core API configuration
        self.COHRE_API_KEY = os.getenv('COHERE_API_KEY')
        self.QDRANT_API_KEY = os.getenv('QDRANT_API_KEY')
        self.QDRANT_URL = os.getenv('QDRANT_URL', 'http://localhost:6333')

        # Application settings
        self.BASE_URL = os.getenv('BASE_URL', 'http://localhost:8000')
        self.QDRANT_COLLECTION_NAME = os.getenv('QDRANT_COLLECTION_NAME', 'rag_embeddings')
        self.CHUNK_SIZE = int(os.getenv('CHUNK_SIZE', '512'))
        self.CHUNK_OVERLAP = int(os.getenv('CHUNK_OVERLAP', '64'))
        self.COHRE_MODEL = os.getenv('COHERE_MODEL', 'embed-multilingual-v2.0')
        self.MAX_URLS = int(os.getenv('MAX_URLS', '5'))
        self.BATCH_SIZE = int(os.getenv('BATCH_SIZE', '10'))

        # Rate limiting
        self.RATE_LIMIT_ENABLED = os.getenv('RATE_LIMIT_ENABLED', 'true').lower() == 'true'
        self.DEFAULT_RATE_LIMIT = os.getenv('DEFAULT_RATE_LIMIT', '10/minute')

        # Vector database
        self.VECTOR_DIMENSION = int(os.getenv('VECTOR_DIMENSION', '768'))
        self.DISTANCE_METRIC = os.getenv('DISTANCE_METRIC', 'Cosine')

        # Application settings
        self.LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
        self.DEBUG = os.getenv('DEBUG', 'false').lower() == 'true'
        self.MAX_RETRIES = int(os.getenv('MAX_RETRIES', '3'))
        self.RETRY_DELAY = int(os.getenv('RETRY_DELAY', '1'))

        # Performance settings
        self.CONCURRENT_REQUESTS = int(os.getenv('CONCURRENT_REQUESTS', '5'))
        self.TIMEOUT_SECONDS = int(os.getenv('TIMEOUT_SECONDS', '30'))

        # Filtering options
        self.INCLUDE_PATTERNS = os.getenv('INCLUDE_PATTERNS', '')
        self.EXCLUDE_PATTERNS = os.getenv('EXCLUDE_PATTERNS', '*.pdf,*.doc,*.jpg,*.png')

        # Validate required configuration
        self._validate_config()

    def _validate_config(self):
        """Validate that required configuration is present."""
        required_vars = []

        if not self.COHRE_API_KEY:
            required_vars.append('COHERE_API_KEY')

        if not self.QDRANT_API_KEY:
            required_vars.append('QDRANT_API_KEY')

        if not self.QDRANT_URL:
            required_vars.append('QDRANT_URL')

        if required_vars:
            logging.warning(f"Missing required environment variables: {', '.join(required_vars)}")

    def get_env_name(self) -> str:
        """Get the current environment name."""
        return os.getenv('ENVIRONMENT', 'development').lower()

    def is_production(self) -> bool:
        """Check if running in production environment."""
        return self.get_env_name() == 'production'

    def is_staging(self) -> bool:
        """Check if running in staging environment."""
        return self.get_env_name() == 'staging'

    def is_development(self) -> bool:
        """Check if running in development environment."""
        return self.get_env_name() == 'development'


class DevelopmentConfig(Config):
    """Development-specific configuration."""

    def __init__(self):
        super().__init__()
        # Override development-specific settings
        if self.is_development():
            self.LOG_LEVEL = os.getenv('LOG_LEVEL', 'DEBUG')
            self.DEBUG = True
            self.BASE_URL = os.getenv('BASE_URL', 'http://localhost:8000')


class ProductionConfig(Config):
    """Production-specific configuration."""

    def __init__(self):
        super().__init__()
        # Override production-specific settings
        if self.is_production():
            self.LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
            self.DEBUG = False
            # Additional production-specific validations
            if not self.COHRE_API_KEY or not self.QDRANT_API_KEY:
                raise ValueError("Production environment requires API keys to be set")


class StagingConfig(Config):
    """Staging-specific configuration."""

    def __init__(self):
        super().__init__()
        # Override staging-specific settings
        if self.is_staging():
            self.LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
            self.DEBUG = os.getenv('DEBUG', 'false').lower() == 'true'


def get_config() -> Config:
    """Get the appropriate configuration based on environment."""
    env_name = os.getenv('ENVIRONMENT', 'development').lower()

    if env_name == 'production':
        return ProductionConfig()
    elif env_name == 'staging':
        return StagingConfig()
    else:
        return DevelopmentConfig()


# Initialize the configuration
config = get_config()


def get_environment_info() -> dict:
    """Get environment-specific information for debugging."""
    return {
        'environment': config.get_env_name(),
        'is_production': config.is_production(),
        'is_staging': config.is_staging(),
        'is_development': config.is_development(),
        'base_url': config.BASE_URL,
        'qdrant_url': config.QDRANT_URL,
        'log_level': config.LOG_LEVEL,
        'debug': config.DEBUG
    }


if __name__ == "__main__":
    # Example usage
    print("Environment Configuration:")
    print(f"Environment: {config.get_env_name()}")
    print(f"Base URL: {config.BASE_URL}")
    print(f"Qdrant URL: {config.QDRANT_URL}")
    print(f"Log Level: {config.LOG_LEVEL}")
    print(f"Debug Mode: {config.DEBUG}")