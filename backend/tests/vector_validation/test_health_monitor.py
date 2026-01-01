"""
Tests for health monitoring functionality
"""
import pytest
from unittest.mock import Mock, patch
from src.vector_validation.validation_engine import ValidationEngine
from src.vector_validation.qdrant_client import QdrantClientWrapper


class TestHealthMonitoring:
    """
    Test class for health monitoring functionality
    """

    def test_check_pipeline_health(self):
        """
        Test pipeline health check returns proper status
        """
        with patch('src.vector_validation.validation_engine.QdrantClientWrapper') as mock_qdrant_class:
            mock_qdrant_instance = Mock()
            mock_qdrant_instance.health_check.return_value = True
            mock_qdrant_instance.count_vectors.return_value = 100
            mock_qdrant_class.return_value = mock_qdrant_instance

            engine = ValidationEngine()

            # Mock the test_basic_retrieval method to avoid complex setup
            with patch.object(engine, 'test_basic_retrieval'):
                health_status = engine.check_pipeline_health()

                assert 'overall_status' in health_status
                assert 'qdrant_connection' in health_status
                assert 'validation_engine' in health_status
                assert 'metrics_calculator' in health_status
                assert health_status['qdrant_connection'] is True

    def test_run_health_monitoring_check(self):
        """
        Test comprehensive health monitoring check
        """
        with patch('src.vector_validation.validation_engine.QdrantClientWrapper') as mock_qdrant_class:
            mock_qdrant_instance = Mock()
            mock_qdrant_instance.health_check.return_value = True
            mock_qdrant_instance.count_vectors.return_value = 100
            mock_qdrant_class.return_value = mock_qdrant_instance

            engine = ValidationEngine()

            # Mock the test_basic_retrieval method to avoid complex setup
            with patch.object(engine, 'test_basic_retrieval'):
                health_report = engine.run_health_monitoring_check()

                assert 'overall_status' in health_report
                assert 'vector_count' in health_report
                assert 'response_time' in health_report

    def test_generate_health_report(self):
        """
        Test health report generation
        """
        with patch('src.vector_validation.validation_engine.QdrantClientWrapper') as mock_qdrant_class:
            mock_qdrant_instance = Mock()
            mock_qdrant_instance.health_check.return_value = True
            mock_qdrant_instance.count_vectors.return_value = 100
            mock_qdrant_class.return_value = mock_qdrant_instance

            engine = ValidationEngine()

            # Mock the test_basic_retrieval method to avoid complex setup
            with patch.object(engine, 'test_basic_retrieval'):
                health_report = engine.generate_health_report()

                assert 'title' in health_report
                assert 'status' in health_report
                assert 'health_details' in health_report
                assert 'recommendations' in health_report
                assert health_report['title'] == "Pipeline Health Report"

    def test_generate_performance_alert(self):
        """
        Test performance alert generation
        """
        engine = ValidationEngine()

        # Test alert when value exceeds threshold
        alert = engine.generate_performance_alert("response_time", 3.0, 2.0, "upper")
        assert alert['is_alert'] is True
        assert alert['alert_level'] == "critical"

        # Test no alert when value is within threshold
        alert = engine.generate_performance_alert("response_time", 1.0, 2.0, "upper")
        assert alert['is_alert'] is False
        assert alert['alert_level'] == "info"

    def test_check_performance_thresholds(self):
        """
        Test performance threshold checking
        """
        engine = ValidationEngine()

        # Test within threshold
        result = engine.check_performance_thresholds(1.0, 2.0)
        assert result['within_threshold'] is True
        assert result['alert_level'] == "info"

        # Test exceeding threshold
        result = engine.check_performance_thresholds(3.0, 2.0)
        assert result['within_threshold'] is False
        assert result['alert_level'] == "warning"

    def test_collect_pipeline_metrics(self):
        """
        Test pipeline metrics collection
        """
        with patch('src.vector_validation.validation_engine.QdrantClientWrapper') as mock_qdrant_class:
            mock_qdrant_instance = Mock()
            mock_qdrant_instance.health_check.return_value = True
            mock_qdrant_instance.count_vectors.return_value = 100
            mock_qdrant_instance.get_collection_info.return_value = Mock()
            mock_qdrant_instance.get_collection_info.return_value.vectors_count = 100
            mock_qdrant_instance.get_collection_info.return_value.indexed_vectors_count = 100
            mock_qdrant_class.return_value = mock_qdrant_instance

            engine = ValidationEngine()

            # Mock the test_basic_retrieval method to avoid complex setup
            with patch.object(engine, 'test_basic_retrieval'):
                metrics = engine.collect_pipeline_metrics()

                assert 'timestamp' in metrics
                assert 'health_status' in metrics
                assert 'qdrant_connection' in metrics
                assert 'vector_count' in metrics