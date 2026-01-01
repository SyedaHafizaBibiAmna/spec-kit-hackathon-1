"""
Qdrant client module for vector validation
"""
from typing import List, Dict, Any, Optional
import logging
from qdrant_client import QdrantClient
from qdrant_client.http import models
from qdrant_client.http.models import Distance, VectorParams
from .config import get_config


logger = logging.getLogger(__name__)


class QdrantClientWrapper:
    """
    Wrapper class for Qdrant client operations specific to vector validation
    """

    def __init__(self, host: Optional[str] = None, port: Optional[int] = None,
                 api_key: Optional[str] = None, collection_name: Optional[str] = None):
        """
        Initialize Qdrant client with configuration
        """
        config = get_config()
        self.host = host or config.get('QDRANT_HOST', 'localhost')
        self.port = port or config.get('QDRANT_PORT', 6333)
        self.api_key = api_key or config.get('QDRANT_API_KEY')
        self.collection_name = collection_name or config.get('QDRANT_COLLECTION_NAME', 'book_embeddings')

        # Initialize the Qdrant client
        if self.api_key:
            self.client = QdrantClient(
                url=f"http://{self.host}:{self.port}",
                api_key=self.api_key
            )
        else:
            self.client = QdrantClient(host=self.host, port=self.port)

    def health_check(self) -> bool:
        """
        Perform a health check on the Qdrant connection
        """
        try:
            health = self.client.health()
            logger.info(f"Qdrant health check: {health}")
            return True
        except Exception as e:
            logger.error(f"Qdrant health check failed: {e}")
            return False

    def get_collection_info(self) -> Optional[Dict[str, Any]]:
        """
        Get information about the collection
        """
        try:
            collection_info = self.client.get_collection(self.collection_name)
            return collection_info
        except Exception as e:
            logger.error(f"Failed to get collection info: {e}")
            return None

    def search_vectors(self, query_vector: List[float], top_k: int = 5,
                      filters: Optional[Dict] = None) -> List[Dict[str, Any]]:
        """
        Search for similar vectors in the collection
        """
        try:
            # Validate inputs
            if not query_vector or len(query_vector) == 0:
                logger.warning("Empty query vector provided")
                return []

            if top_k <= 0:
                logger.warning(f"Invalid top_k value: {top_k}, using default of 5")
                top_k = 5

            if top_k > 100:  # Set a reasonable upper limit
                logger.warning(f"top_k value {top_k} is very high, limiting to 100 for performance")
                top_k = 100

            # Prepare filters if provided
            qdrant_filters = None
            if filters:
                filter_conditions = []
                for key, value in filters.items():
                    filter_conditions.append(
                        models.FieldCondition(
                            key=key,
                            match=models.MatchValue(value=value)
                        )
                    )

                if filter_conditions:
                    qdrant_filters = models.Filter(
                        must=filter_conditions
                    )

            # Perform the search
            search_results = self.client.search(
                collection_name=self.collection_name,
                query_vector=query_vector,
                limit=top_k,
                query_filter=qdrant_filters
            )

            # Format results
            formatted_results = []
            for result in search_results:
                formatted_result = {
                    'id': result.id,
                    'content': result.payload.get('content', ''),
                    'similarity_score': result.score,
                    'source_document': result.payload.get('source_document', ''),
                    'metadata': result.payload,
                    'position': result.payload.get('position', 0)
                }
                formatted_results.append(formatted_result)

            # Handle case where no relevant results are found
            if not formatted_results:
                logger.info(f"No results found for query vector of length {len(query_vector)}")

            return formatted_results

        except Exception as e:
            logger.error(f"Vector search failed: {e}")
            # Handle the case when Qdrant is unavailable
            if "connection" in str(e).lower() or "timeout" in str(e).lower():
                logger.critical("Qdrant connection unavailable - check connection and availability")
            return []

    def count_vectors(self) -> int:
        """
        Count the number of vectors in the collection
        """
        try:
            count = self.client.count(
                collection_name=self.collection_name
            )
            return count.count
        except Exception as e:
            logger.error(f"Failed to count vectors: {e}")
            return 0