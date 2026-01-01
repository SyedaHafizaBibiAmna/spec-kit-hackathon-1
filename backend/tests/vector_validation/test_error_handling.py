"""
Tests for error handling and edge cases from specification
"""
import pytest
from unittest.mock import Mock, patch
from src.vector_validation.validation_engine import ValidationEngine
from src.vector_validation.qdrant_client import QdrantClientWrapper
from src.vector_validation.models import ValidationMetrics, RetrievedChunk


class TestErrorHandlingAndEdgeCases:
    """
    Test class for error handling and edge cases
    """

    def test_qdrant_unavailable_during_validation(self):
        """
        Test: What happens when Qdrant is temporarily unavailable during validation?
        """
        with patch('src.vector_validation.validation_engine.QdrantClientWrapper') as mock_qdrant_class:
            mock_qdrant_instance = Mock()
            mock_qdrant_instance.search_vectors.side_effect = Exception("Connection failed - Qdrant unavailable")
            mock_qdrant_class.return_value = mock_qdrant_instance

            engine = ValidationEngine()

            # Should handle the error gracefully and return appropriate result
            result = engine.validate_single_query("test query", ["doc1"])

            # Result should have appropriate status for error case
            assert result.status in ["pass", "partial", "fail"]
            # Should have no retrieved chunks since Qdrant was unavailable
            assert len(result.retrieved_chunks) == 0

    def test_no_relevant_results_found(self):
        """
        Test: How does the system handle queries that return no relevant results?
        """
        with patch('src.vector_validation.validation_engine.QdrantClientWrapper') as mock_qdrant_class:
            mock_qdrant_instance = Mock()
            # Return empty list simulating no relevant results found
            mock_qdrant_instance.search_vectors.return_value = []
            mock_qdrant_class.return_value = mock_qdrant_instance

            engine = ValidationEngine()

            result = engine.validate_single_query("test query with no matches", [])

            # Should still return a result object but with no retrieved chunks
            assert result is not None
            assert len(result.retrieved_chunks) == 0
            # Metrics should reflect the lack of results
            assert result.validation_metrics.precision == 0.0
            assert result.status in ["pass", "partial", "fail"]

    def test_corrupted_embeddings_handling(self):
        """
        Test: What if the vector embeddings in Qdrant are corrupted or incomplete?
        Testing with invalid/malformed vector data
        """
        with patch('src.vector_validation.validation_engine.QdrantClientWrapper') as mock_qdrant_class:
            mock_qdrant_instance = Mock()
            # Simulate corrupted/incomplete embeddings with missing fields
            mock_qdrant_instance.search_vectors.return_value = [
                {
                    'id': 'doc1',
                    'content': '',  # Empty content (corrupted)
                    'similarity_score': 0.0,  # Low score (potentially corrupted)
                    'source_document': '',
                    'metadata': {},
                    'position': 0
                }
            ]
            mock_qdrant_class.return_value = mock_qdrant_instance

            engine = ValidationEngine()

            result = engine.validate_single_query("test query", ["doc1"])

            # Should handle corrupted data gracefully
            assert result is not None
            if result.retrieved_chunks:
                chunk = result.retrieved_chunks[0]
                # Even with corrupted data, should still have a chunk object
                assert chunk.id == 'doc1'

    def test_extremely_long_query_handling(self):
        """
        Test: How does validation handle extremely long queries?
        """
        with patch('src.vector_validation.validation_engine.QdrantClientWrapper') as mock_qdrant_class:
            mock_qdrant_instance = Mock()
            mock_qdrant_instance.search_vectors.return_value = [
                {
                    'id': 'doc1',
                    'content': 'Sample content',
                    'similarity_score': 0.95,
                    'source_document': 'doc1.pdf',
                    'metadata': {'author': 'test'},
                    'position': 1
                }
            ]
            mock_qdrant_class.return_value = mock_qdrant_instance

            engine = ValidationEngine()

            # Test with extremely long query (over 10000 chars)
            extremely_long_query = "This is a very long query. " * 2000  # ~50k chars

            result = engine.validate_single_query(extremely_long_query, ["doc1"])

            # Should handle the long query without crashing
            assert result is not None
            assert result.status in ["pass", "partial", "fail"]

    def test_malformed_query_handling(self):
        """
        Test: How does validation handle malformed queries?
        """
        with patch('src.vector_validation.validation_engine.QdrantClientWrapper') as mock_qdrant_class:
            mock_qdrant_instance = Mock()
            mock_qdrant_instance.search_vectors.return_value = []
            mock_qdrant_class.return_value = mock_qdrant_instance

            engine = ValidationEngine()

            # Test with empty query
            with pytest.raises(ValueError):
                engine.validate_single_query("", ["doc1"])

            # Test with whitespace-only query
            with pytest.raises(ValueError):
                engine.validate_single_query("   \t\n   ", ["doc1"])

    def test_batch_processing_error_handling(self):
        """
        Test error handling in batch processing scenarios
        """
        with patch('src.vector_validation.validation_engine.QdrantClientWrapper') as mock_qdrant_class:
            mock_qdrant_instance = Mock()
            # Make it fail on one of the queries to test error handling
            def mock_search(query_vector, top_k=5, filters=None):
                if len(query_vector) > 1000:  # Simulate error condition
                    return []
                return [
                    {
                        'id': 'doc1',
                        'content': 'Sample content',
                        'similarity_score': 0.95,
                        'source_document': 'doc1.pdf',
                        'metadata': {'author': 'test'},
                        'position': 1
                    }
                ]

            mock_qdrant_instance.search_vectors.side_effect = mock_search
            mock_qdrant_class.return_value = mock_qdrant_instance

            engine = ValidationEngine()

            queries = [
                {'query_text': 'normal query', 'expected_ids': ['doc1']},
                {'query_text': 'another normal query', 'expected_ids': ['doc2']},
            ]

            results = engine.validate_batch_queries(queries, batch_size=2)

            # Should handle errors gracefully and still return results for successful queries
            assert len(results) == 2
            for result in results:
                assert result.status in ["pass", "partial", "fail"]

    def test_large_batch_size_handling(self):
        """
        Test handling of large batch sizes
        """
        with patch('src.vector_validation.validation_engine.QdrantClientWrapper') as mock_qdrant_class:
            mock_qdrant_instance = Mock()
            mock_qdrant_instance.search_vectors.return_value = [
                {
                    'id': 'doc1',
                    'content': 'Sample content',
                    'similarity_score': 0.95,
                    'source_document': 'doc1.pdf',
                    'metadata': {'author': 'test'},
                    'position': 1
                }
            ]
            mock_qdrant_class.return_value = mock_qdrant_instance

            engine = ValidationEngine()

            # Create a large batch of queries
            queries = [{'query_text': f'query {i}', 'expected_ids': [f'doc{i}']} for i in range(50)]

            results = engine.validate_batch_queries(queries, batch_size=50)

            # Should handle large batch without issues
            assert len(results) == 50
            for result in results:
                assert result.status in ["pass", "partial", "fail"]

    def test_invalid_top_k_values(self):
        """
        Test handling of invalid top_k values in search
        """
        with patch('src.vector_validation.qdrant_client.QdrantClient') as mock_qdrant_class, \
             patch('src.vector_validation.qdrant_client.models'):
            # Mock the Qdrant client parts we need
            mock_client_instance = Mock()
            mock_client_instance.search.return_value = []
            mock_qdrant_class.return_value = mock_client_instance

            client = QdrantClientWrapper()

            # Test with negative top_k
            results = client.search_vectors([0.1, 0.2], top_k=-1)
            # Should handle gracefully and use default

            # Test with very large top_k
            results = client.search_vectors([0.1, 0.2], top_k=1000)
            # Should handle gracefully and potentially limit

            assert True  # If we reach here, no exceptions were raised

    def test_empty_query_vector_handling(self):
        """
        Test handling of empty query vectors
        """
        with patch('src.vector_validation.qdrant_client.QdrantClient') as mock_qdrant_class:
            mock_client_instance = Mock()
            mock_qdrant_class.return_value = mock_client_instance

            client = QdrantClientWrapper()

            # Test with empty query vector
            results = client.search_vectors([])

            # Should return empty results without crashing
            assert results == []

    def test_comprehensive_validation_error_handling(self):
        """
        Test error handling in comprehensive validation
        """
        with patch('src.vector_validation.validation_engine.QdrantClientWrapper') as mock_qdrant_class:
            mock_qdrant_instance = Mock()
            mock_qdrant_instance.search_vectors.return_value = []
            mock_qdrant_class.return_value = mock_qdrant_instance

            engine = ValidationEngine()

            # Run comprehensive validation that will result in no matches
            result = engine.run_comprehensive_validation(num_samples=2, top_k=1, similarity_threshold=0.9)

            # Should still return a valid result even with no matches
            assert 'success_rate' in result
            assert 'avg_precision' in result
            assert result['total_queries'] == 2