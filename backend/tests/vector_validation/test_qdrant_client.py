"""
Tests for Qdrant client wrapper
"""
import pytest
from unittest.mock import Mock, patch
from src.vector_validation.qdrant_client import QdrantClientWrapper


class TestQdrantClientWrapper:
    """
    Test class for QdrantClientWrapper
    """

    def test_initialization_with_defaults(self):
        """
        Test initialization with default configuration
        """
        with patch('src.vector_validation.qdrant_client.QdrantClient') as mock_qdrant:
            client = QdrantClientWrapper()
            assert client.host == 'localhost'
            assert client.port == 6333
            assert client.collection_name == 'book_embeddings'

    def test_health_check_success(self):
        """
        Test health check returns True when Qdrant is healthy
        """
        with patch('src.vector_validation.qdrant_client.QdrantClient') as mock_qdrant_class:
            mock_client_instance = Mock()
            mock_client_instance.health.return_value = {'title': 'qdrant - vector search engine', 'version': '1.0.0'}
            mock_qdrant_class.return_value = mock_client_instance

            client = QdrantClientWrapper()
            result = client.health_check()

            assert result is True
            mock_client_instance.health.assert_called_once()

    def test_health_check_failure(self):
        """
        Test health check returns False when Qdrant is not accessible
        """
        with patch('src.vector_validation.qdrant_client.QdrantClient') as mock_qdrant_class:
            mock_client_instance = Mock()
            mock_client_instance.health.side_effect = Exception("Connection failed")
            mock_qdrant_class.return_value = mock_client_instance

            client = QdrantClientWrapper()
            result = client.health_check()

            assert result is False

    def test_search_vectors_success(self):
        """
        Test vector search returns formatted results
        """
        with patch('src.vector_validation.qdrant_client.QdrantClient') as mock_qdrant_class:
            # Mock the search result
            mock_search_result = [
                Mock(),
                Mock()
            ]
            mock_search_result[0].id = 'doc1'
            mock_search_result[0].payload = {
                'content': 'Sample content 1',
                'source_document': 'doc1.pdf',
                'position': 1
            }
            mock_search_result[0].score = 0.95

            mock_search_result[1].id = 'doc2'
            mock_search_result[1].payload = {
                'content': 'Sample content 2',
                'source_document': 'doc2.pdf',
                'position': 2
            }
            mock_search_result[1].score = 0.85

            mock_client_instance = Mock()
            mock_client_instance.search.return_value = mock_search_result
            mock_qdrant_class.return_value = mock_client_instance

            client = QdrantClientWrapper()
            results = client.search_vectors([0.1, 0.2, 0.3], top_k=2)

            assert len(results) == 2
            assert results[0]['id'] == 'doc1'
            assert results[0]['content'] == 'Sample content 1'
            assert results[0]['similarity_score'] == 0.95
            assert results[1]['id'] == 'doc2'
            assert results[1]['content'] == 'Sample content 2'
            assert results[1]['similarity_score'] == 0.85

    def test_search_vectors_failure(self):
        """
        Test vector search returns empty list on failure
        """
        with patch('src.vector_validation.qdrant_client.QdrantClient') as mock_qdrant_class:
            mock_client_instance = Mock()
            mock_client_instance.search.side_effect = Exception("Search failed")
            mock_qdrant_class.return_value = mock_client_instance

            client = QdrantClientWrapper()
            results = client.search_vectors([0.1, 0.2, 0.3], top_k=2)

            assert results == []

    def test_count_vectors_success(self):
        """
        Test counting vectors returns correct count
        """
        with patch('src.vector_validation.qdrant_client.QdrantClient') as mock_qdrant_class:
            mock_count_result = Mock()
            mock_count_result.count = 150
            mock_client_instance = Mock()
            mock_client_instance.count.return_value = mock_count_result
            mock_qdrant_class.return_value = mock_client_instance

            client = QdrantClientWrapper()
            count = client.count_vectors()

            assert count == 150

    def test_count_vectors_failure(self):
        """
        Test counting vectors returns 0 on failure
        """
        with patch('src.vector_validation.qdrant_client.QdrantClient') as mock_qdrant_class:
            mock_client_instance = Mock()
            mock_client_instance.count.side_effect = Exception("Count failed")
            mock_qdrant_class.return_value = mock_client_instance

            client = QdrantClientWrapper()
            count = client.count_vectors()

            assert count == 0