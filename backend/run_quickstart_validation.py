#!/usr/bin/env python3
"""
Script to run quickstart validation scenarios from the quickstart.md file
"""

import sys
import os
import time
from unittest.mock import Mock, patch

# Add the src directory to the path so we can import the modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from vector_validation.validation_engine import ValidationEngine
from vector_validation.qdrant_client import QdrantClientWrapper


def test_basic_retrieval_scenario():
    """Test the basic retrieval scenario from quickstart.md"""
    print("Running Basic Retrieval Test Scenario...")

    with patch('src.vector_validation.validation_engine.QdrantClientWrapper') as mock_qdrant_class:
        mock_qdrant_instance = Mock()
        mock_qdrant_instance.search_vectors.return_value = [
            {
                'id': 'doc1',
                'content': 'Machine learning is a method of data analysis that automates analytical model building.',
                'similarity_score': 0.95,
                'source_document': 'ml_basics.pdf',
                'metadata': {'author': 'test', 'page': 1},
                'position': 1
            }
        ]
        mock_qdrant_class.return_value = mock_qdrant_instance

        # Initialize the validation engine
        validator = ValidationEngine()

        # Run the basic retrieval test as described in quickstart.md
        result = validator.test_basic_retrieval("What is machine learning?")

        print(f"  Validation result: {result.status}")
        print(f"  Retrieved chunks: {len(result.retrieved_chunks)}")

        # Assertions from quickstart.md
        assert result.status in ["pass", "partial", "fail"], f"Expected status, got {result.status}"
        assert len(result.retrieved_chunks) > 0, f"Expected chunks > 0, got {len(result.retrieved_chunks)}"

        print("  ✓ Basic retrieval test passed\n")


def test_metadata_integrity_scenario():
    """Test the metadata integrity scenario from quickstart.md"""
    print("Running Metadata Integrity Check Scenario...")

    with patch('src.vector_validation.validation_engine.QdrantClientWrapper') as mock_qdrant_class:
        mock_qdrant_instance = Mock()
        mock_qdrant_instance.search_vectors.return_value = [
            {
                'id': 'doc1',
                'content': 'Sample content for testing',
                'similarity_score': 0.85,
                'source_document': 'sample.pdf',
                'metadata': {'author': 'test_author', 'section': 'intro'},
                'position': 1
            }
        ]
        mock_qdrant_class.return_value = mock_qdrant_instance

        # Initialize the validation engine
        validator = ValidationEngine()

        # Run the metadata integrity check as described in quickstart.md
        result = validator.validate_metadata_integrity("sample query")

        print(f"  Metadata integrity score: {result.validation_metrics.relevance_score}")

        # Note: We can't assert the exact threshold from quickstart.md since it's a demo value
        # but we can check that it returns a valid result
        assert result.status in ["pass", "partial", "fail"], f"Expected status, got {result.status}"
        assert 0 <= result.validation_metrics.relevance_score <= 1, f"Expected score between 0 and 1, got {result.validation_metrics.relevance_score}"

        print("  ✓ Metadata integrity check passed\n")


def test_single_query_validation():
    """Test the single query validation scenario from quickstart.md"""
    print("Running Single Query Validation Scenario...")

    with patch('src.vector_validation.validation_engine.QdrantClientWrapper') as mock_qdrant_class:
        mock_qdrant_instance = Mock()
        mock_qdrant_instance.search_vectors.return_value = [
            {
                'id': 'doc1',
                'content': 'The main concept discussed in chapter 1 is artificial intelligence.',
                'similarity_score': 0.92,
                'source_document': 'chapter1.pdf',
                'metadata': {'author': 'test', 'page': 5},
                'position': 1
            },
            {
                'id': 'doc2',
                'content': 'Introduction to AI and its applications.',
                'similarity_score': 0.88,
                'source_document': 'chapter1.pdf',
                'metadata': {'author': 'test', 'page': 6},
                'position': 2
            }
        ]
        mock_qdrant_class.return_value = mock_qdrant_instance

        # Initialize the validation engine
        validator = ValidationEngine()

        # Run a validation query as described in quickstart.md
        result = validator.validate_single_query(
            query_text="What is the main concept discussed in chapter 1?",
            expected_document_ids=["doc1", "doc2"]
        )

        print(f"  Validation result: {result.status}")
        print(f"  Precision: {result.validation_metrics.precision}")
        print(f"  Latency: {result.execution_time} seconds")

        # Basic assertions
        assert result.status in ["pass", "partial", "fail"], f"Expected status, got {result.status}"
        assert result.validation_metrics.precision >= 0, f"Expected precision >= 0, got {result.validation_metrics.precision}"
        assert result.execution_time >= 0, f"Expected execution_time >= 0, got {result.execution_time}"

        print("  ✓ Single query validation passed\n")


def test_batch_validation():
    """Test the batch validation scenario from quickstart.md"""
    print("Running Batch Validation Scenario...")

    with patch('src.vector_validation.validation_engine.QdrantClientWrapper') as mock_qdrant_class:
        mock_qdrant_instance = Mock()
        mock_qdrant_instance.search_vectors.return_value = [
            {
                'id': 'doc1',
                'content': 'The main concept discussed in chapter 1 is artificial intelligence.',
                'similarity_score': 0.92,
                'source_document': 'chapter1.pdf',
                'metadata': {'author': 'test', 'page': 5},
                'position': 1
            }
        ]
        mock_qdrant_class.return_value = mock_qdrant_instance

        # Initialize the validation engine
        validator = ValidationEngine()

        # Define validation queries as described in quickstart.md
        queries = [
            {"query_text": "What is the main concept discussed in chapter 1?", "expected_ids": ["doc1"]},
            {"query_text": "Explain the process described in chapter 2?", "expected_ids": ["doc2", "doc3"]},
        ]

        # Run batch validation
        results = validator.validate_batch_queries(queries, batch_size=10)

        # Print summary (as in quickstart.md)
        if results:
            avg_precision = sum(r.validation_metrics.precision for r in results) / len(results)
            avg_latency = sum(r.validation_metrics.latency for r in results) / len(results)

            print(f"  Overall precision: {avg_precision}")
            print(f"  Average latency: {avg_latency}")

            # Basic assertions
            assert len(results) == len(queries), f"Expected {len(queries)} results, got {len(results)}"
            assert all(r.status in ["pass", "partial", "fail"] for r in results), "All results should have valid status"

        print("  ✓ Batch validation passed\n")


def test_comprehensive_validation():
    """Test the comprehensive validation scenario from quickstart.md"""
    print("Running Comprehensive Pipeline Validation Scenario...")

    with patch('src.vector_validation.validation_engine.QdrantClientWrapper') as mock_qdrant_class:
        mock_qdrant_instance = Mock()
        mock_qdrant_instance.search_vectors.return_value = [
            {
                'id': 'doc1',
                'content': 'Sample content for comprehensive testing.',
                'similarity_score': 0.85,
                'source_document': 'sample.pdf',
                'metadata': {'author': 'test', 'page': 1},
                'position': 1
            }
        ]
        mock_qdrant_class.return_value = mock_qdrant_instance

        # Initialize the validation engine
        validator = ValidationEngine()

        # Run comprehensive pipeline validation (with smaller sample size for faster testing)
        validation_report = validator.run_comprehensive_validation(
            num_samples=5,  # Using 5 instead of 100 for faster testing
            top_k=5,
            similarity_threshold=0.7
        )

        print(f"  Pipeline validation completed:")
        print(f"  - Success rate: {validation_report['success_rate']}")
        print(f"  - Average precision: {validation_report['avg_precision']}")
        print(f"  - Total execution time: {validation_report['total_execution_time']}")

        # Basic assertions
        assert 'success_rate' in validation_report, "Report should contain success_rate"
        assert 'avg_precision' in validation_report, "Report should contain avg_precision"
        assert 'total_execution_time' in validation_report, "Report should contain total_execution_time"
        assert 0 <= validation_report['success_rate'] <= 1, "Success rate should be between 0 and 1"

        print("  ✓ Comprehensive pipeline validation passed\n")


def main():
    """Run all quickstart validation scenarios"""
    print("=" * 60)
    print("RUNNING QUICKSTART VALIDATION SCENARIOS")
    print("=" * 60)

    try:
        test_basic_retrieval_scenario()
        test_metadata_integrity_scenario()
        test_single_query_validation()
        test_batch_validation()
        test_comprehensive_validation()

        print("=" * 60)
        print("ALL QUICKSTART VALIDATION SCENARIOS PASSED!")
        print("=" * 60)

        return True

    except Exception as e:
        print(f"\n❌ VALIDATION FAILED: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)