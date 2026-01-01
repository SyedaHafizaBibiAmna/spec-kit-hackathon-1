"""
Validation engine for vector retrieval pipeline
"""
from typing import List, Dict, Any, Optional
import logging
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from .qdrant_client import QdrantClientWrapper
from .models import ValidationQuery, ValidationResult, RetrievedChunk, ValidationMetrics
from .metrics_calculator import MetricsCalculator
from .config import get_config


logger = logging.getLogger(__name__)


class ValidationEngine:
    """
    Main validation engine that orchestrates the validation process
    """

    def __init__(self, qdrant_client: Optional[QdrantClientWrapper] = None):
        """
        Initialize the validation engine
        """
        self.config = get_config()
        self.qdrant_client = qdrant_client or QdrantClientWrapper()
        self.metrics_calculator = MetricsCalculator()

        # Set up logger with appropriate level from config
        self.logger = logging.getLogger(__name__)
        self.logger.setLevel(self.config.get('LOG_LEVEL', 'INFO'))

        # Initialize cache for performance optimization
        self.query_cache = {}
        self.cache_size_limit = 1000  # Maximum number of cached items

    def _get_cache_key(self, query_text: str, top_k: int, expected_document_ids: List[str]) -> str:
        """
        Generate a cache key for the given parameters
        """
        import hashlib
        key_string = f"{query_text}_{top_k}_{sorted(expected_document_ids)}"
        return hashlib.md5(key_string.encode()).hexdigest()

    def _cleanup_cache(self):
        """
        Clean up the cache if it exceeds the size limit
        """
        if len(self.query_cache) > self.cache_size_limit:
            # Remove oldest entries (simple FIFO approach)
            oldest_keys = list(self.query_cache.keys())[:len(self.query_cache) - self.cache_size_limit//2]
            for key in oldest_keys:
                del self.query_cache[key]

    def validate_single_query(
        self,
        query_text: str,
        expected_document_ids: Optional[List[str]] = None,
        top_k: Optional[int] = None,
        similarity_threshold: Optional[float] = None
    ) -> ValidationResult:
        """
        Validate a single query against the vector database
        """
        start_time = time.time()

        # Use defaults if not provided
        top_k = top_k or self.config.get('TOP_K_DEFAULT', 5)
        similarity_threshold = similarity_threshold or self.config.get('SIMILARITY_THRESHOLD', 0.7)
        expected_document_ids = expected_document_ids or []

        # Generate cache key
        cache_key = self._get_cache_key(query_text, top_k, expected_document_ids)

        # Check if result is in cache
        if cache_key in self.query_cache:
            self.logger.debug(f"Cache hit for query: {query_text[:50]}...")
            cached_result = self.query_cache[cache_key]
            # Update timestamp and return cached result
            cached_result.execution_time = time.time() - start_time  # Update execution time
            self.logger.info(f"Validation completed from cache: {cached_result.status} with precision {cached_result.validation_metrics.precision:.2f}")
            return cached_result

        # Create a validation query
        validation_query = ValidationQuery(
            id=f"query_{int(start_time)}",
            query_text=query_text,
            expected_results=expected_document_ids,
            query_type="factual"  # Default query type
        )

        # Embed the query text (in a real implementation, this would use an embedding model)
        # For now, we'll simulate this by returning a dummy vector
        query_vector = self._embed_query_text(query_text)

        # Search for similar vectors in Qdrant
        retrieved_chunks_data = self.qdrant_client.search_vectors(
            query_vector=query_vector,
            top_k=top_k
        )

        # Convert retrieved data to RetrievedChunk objects
        retrieved_chunks = []
        for chunk_data in retrieved_chunks_data:
            chunk = RetrievedChunk(
                id=chunk_data['id'],
                content=chunk_data['content'],
                similarity_score=chunk_data['similarity_score'],
                source_document=chunk_data['source_document'],
                metadata=chunk_data['metadata'],
                position=chunk_data.get('position', 0)
            )
            retrieved_chunks.append(chunk)

        # Calculate validation metrics
        execution_time = time.time() - start_time
        validation_metrics = self.metrics_calculator.calculate_validation_metrics(
            retrieved_chunks=retrieved_chunks,
            expected_ids=expected_document_ids,
            execution_time=execution_time
        )

        # Determine validation status
        status = self._determine_validation_status(validation_metrics, similarity_threshold)

        # Create validation result
        validation_result = ValidationResult(
            id=f"result_{int(start_time)}",
            query_id=validation_query.id,
            retrieved_chunks=retrieved_chunks,
            validation_metrics=validation_metrics,
            execution_time=execution_time,
            status=status
        )

        # Cache the result if it's not too large
        if len(self.query_cache) < self.cache_size_limit:
            self.query_cache[cache_key] = validation_result
        else:
            self._cleanup_cache()
            self.query_cache[cache_key] = validation_result

        self.logger.info(f"Validation completed: {status} with precision {validation_metrics.precision:.2f}")

        return validation_result

    def validate_batch_queries(
        self,
        queries: List[Dict[str, Any]],
        batch_size: Optional[int] = None
    ) -> List[ValidationResult]:
        """
        Validate multiple queries in batch mode
        """
        batch_size = batch_size or self.config.get('BATCH_SIZE_DEFAULT', 10)
        results = []

        # Process queries in batches
        for i in range(0, len(queries), batch_size):
            batch = queries[i:i + batch_size]
            batch_results = []

            # Process each query in the batch
            for query_data in batch:
                query_text = query_data.get('query_text', '')
                expected_ids = query_data.get('expected_ids', [])
                top_k = query_data.get('top_k')
                similarity_threshold = query_data.get('similarity_threshold')

                result = self.validate_single_query(
                    query_text=query_text,
                    expected_document_ids=expected_ids,
                    top_k=top_k,
                    similarity_threshold=similarity_threshold
                )
                batch_results.append(result)

            results.extend(batch_results)

        self.logger.info(f"Batch validation completed: processed {len(queries)} queries in {len(range(0, len(queries), batch_size))} batches")

        return results

    def validate_batch_queries_optimized(
        self,
        queries: List[Dict[str, Any]],
        batch_size: Optional[int] = None
    ) -> List[ValidationResult]:
        """
        Optimized version of batch validation using vectorized operations where possible
        """
        import asyncio
        from concurrent.futures import ThreadPoolExecutor

        batch_size = batch_size or self.config.get('BATCH_SIZE_DEFAULT', 10)
        results = []

        # Process queries in batches using thread pool for I/O bound operations
        with ThreadPoolExecutor(max_workers=min(batch_size, 10)) as executor:
            for i in range(0, len(queries), batch_size):
                batch = queries[i:i + batch_size]

                # Prepare arguments for each query
                query_args = [
                    (
                        query_data.get('query_text', ''),
                        query_data.get('expected_ids', []),
                        query_data.get('top_k'),
                        query_data.get('similarity_threshold')
                    )
                    for query_data in batch
                ]

                # Submit all queries in the batch to the executor
                futures = [
                    executor.submit(
                        self.validate_single_query,
                        query_text,
                        expected_ids,
                        top_k,
                        similarity_threshold
                    )
                    for query_text, expected_ids, top_k, similarity_threshold in query_args
                ]

                # Collect results
                batch_results = [future.result() for future in futures]
                results.extend(batch_results)

        self.logger.info(f"Optimized batch validation completed: processed {len(queries)} queries in {len(range(0, len(queries), batch_size))} batches")

        return results

    def validate_batch_queries_parallel(
        self,
        queries: List[Dict[str, Any]],
        max_workers: Optional[int] = None
    ) -> List[ValidationResult]:
        """
        Validate multiple queries in parallel
        """
        max_workers = max_workers or min(len(queries), 5)  # Default to 5 workers or number of queries
        results = [None] * len(queries)  # Pre-allocate results list to maintain order

        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # Submit all tasks
            future_to_index = {
                executor.submit(
                    self.validate_single_query,
                    query_data.get('query_text', ''),
                    query_data.get('expected_ids', []),
                    query_data.get('top_k'),
                    query_data.get('similarity_threshold')
                ): i
                for i, query_data in enumerate(queries)
            }

            # Collect results as they complete
            for future in as_completed(future_to_index):
                index = future_to_index[future]
                try:
                    result = future.result()
                    results[index] = result
                except Exception as e:
                    self.logger.error(f"Error validating query at index {index}: {e}")
                    # Create an error result placeholder
                    results[index] = ValidationResult(
                        id=f"error_result_{index}",
                        query_id=f"error_query_{index}",
                        retrieved_chunks=[],
                        validation_metrics=ValidationMetrics(
                            precision=0.0,
                            recall=0.0,
                            f1_score=0.0,
                            mean_reciprocal_rank=0.0,
                            latency=0.0,
                            throughput=0.0,
                            relevance_score=0.0
                        ),
                        execution_time=0.0,
                        status="fail"
                    )

        return [r for r in results if r is not None]  # Remove any None values if there were errors

    def run_comprehensive_validation(
        self,
        num_samples: int = 100,
        top_k: int = 5,
        similarity_threshold: float = 0.7
    ) -> Dict[str, Any]:
        """
        Run comprehensive pipeline validation with sample queries
        """
        import random

        # Generate sample queries (in a real implementation, these would come from a test dataset)
        sample_queries = [
            "What is the main concept discussed in machine learning?",
            "Explain the process described in neural networks?",
            "Describe the algorithms used in data science?",
            "What are the key principles of software engineering?",
            "How does vector similarity work in embeddings?",
            "What is the difference between supervised and unsupervised learning?",
            "Explain the concept of overfitting in machine learning",
            "What are the applications of natural language processing?",
            "How do transformers work in AI models?",
            "What is the role of attention mechanisms in neural networks?"
        ]

        # Select random queries if we need more samples
        queries = []
        for i in range(num_samples):
            query_text = random.choice(sample_queries)
            queries.append({
                'query_text': query_text,
                'expected_ids': [],  # In comprehensive validation, we might not have expected IDs
                'top_k': top_k,
                'similarity_threshold': similarity_threshold
            })

        # Start timing
        start_time = time.time()

        # Run validation
        results = self.validate_batch_queries_parallel(queries)

        # Calculate summary metrics
        total_time = time.time() - start_time
        total_queries = len(results)

        # Calculate aggregate metrics
        avg_precision = sum(r.validation_metrics.precision for r in results) / total_queries if total_queries > 0 else 0
        avg_recall = sum(r.validation_metrics.recall for r in results) / total_queries if total_queries > 0 else 0
        avg_f1 = sum(r.validation_metrics.f1_score for r in results) / total_queries if total_queries > 0 else 0
        avg_latency = sum(r.validation_metrics.latency for r in results) / total_queries if total_queries > 0 else 0
        avg_relevance = sum(r.validation_metrics.relevance_score for r in results) / total_queries if total_queries > 0 else 0

        # Calculate success rate (queries with status 'pass')
        passed_queries = sum(1 for r in results if r.status == 'pass')
        success_rate = passed_queries / total_queries if total_queries > 0 else 0

        # Calculate throughput
        throughput = total_queries / total_time if total_time > 0 else 0

        self.logger.info(f"Comprehensive validation completed: {total_queries} queries, success rate: {success_rate:.2f}, avg precision: {avg_precision:.2f}")

        return {
            'id': f'comprehensive_validation_{int(start_time)}',
            'validation_type': 'comprehensive',
            'num_samples': num_samples,
            'total_queries': total_queries,
            'success_rate': success_rate,
            'avg_precision': avg_precision,
            'avg_recall': avg_recall,
            'avg_f1_score': avg_f1,
            'avg_relevance_score': avg_relevance,
            'avg_latency': avg_latency,
            'throughput': throughput,
            'total_execution_time': total_time,
            'timestamp': time.time(),
            'detailed_results': results
        }

    def _embed_query_text(self, query_text: str) -> List[float]:
        """
        Embed the query text into a vector representation
        In a real implementation, this would use an actual embedding model
        For now, we'll return a dummy vector
        """
        # Validate input query text
        if not query_text or not query_text.strip():
            raise ValueError("Query text cannot be empty or whitespace only")

        # Check for extremely long queries
        if len(query_text) > 10000:  # Set a reasonable limit
            self.logger.warning(f"Query text is very long ({len(query_text)} chars), consider shortening for optimal performance")

        # This is a placeholder - in a real implementation, this would use an embedding model
        # like OpenAI embeddings, Sentence Transformers, etc.
        # For now, return a dummy vector of appropriate size
        # In a real implementation, this would be the actual dimension of your embeddings
        dummy_vector_size = 1536  # Common size for OpenAI embeddings
        return [0.1] * dummy_vector_size

    def _determine_validation_status(self, metrics: ValidationMetrics, threshold: float) -> str:
        """
        Determine validation status based on metrics
        """
        # Simple logic: if precision is above threshold, consider it a pass
        if metrics.precision >= threshold:
            return "pass"
        elif metrics.precision >= threshold * 0.5:  # 50% of threshold
            return "partial"
        else:
            return "fail"

    def check_pipeline_health(self) -> Dict[str, Any]:
        """
        Check the overall health of the validation pipeline
        """
        health_status = {
            'qdrant_connection': False,
            'validation_engine': False,
            'metrics_calculator': False,
            'overall_status': 'unavailable',
            'timestamp': time.time(),
            'details': {}
        }

        try:
            # Check Qdrant connection
            health_status['qdrant_connection'] = self.qdrant_client.health_check()
            health_status['details']['qdrant'] = 'Qdrant connection successful' if health_status['qdrant_connection'] else 'Qdrant connection failed'
        except Exception as e:
            health_status['details']['qdrant'] = f'Qdrant connection error: {str(e)}'

        try:
            # Check if validation engine is functional by running a simple test
            test_result = self.test_basic_retrieval("health check query")
            health_status['validation_engine'] = True
            health_status['details']['validation_engine'] = 'Validation engine operational'
        except Exception as e:
            health_status['validation_engine'] = False
            health_status['details']['validation_engine'] = f'Validation engine error: {str(e)}'

        try:
            # Check metrics calculator
            # Create a dummy result to test metrics calculation
            from .models import RetrievedChunk, ValidationMetrics
            dummy_chunk = RetrievedChunk(
                id="test",
                content="test content",
                similarity_score=0.8,
                source_document="test.pdf",
                metadata={},
                position=1
            )
            dummy_metrics = self.metrics_calculator.calculate_validation_metrics(
                [dummy_chunk],
                ["test"],
                execution_time=0.1
            )
            health_status['metrics_calculator'] = True
            health_status['details']['metrics_calculator'] = 'Metrics calculator operational'
        except Exception as e:
            health_status['metrics_calculator'] = False
            health_status['details']['metrics_calculator'] = f'Metrics calculator error: {str(e)}'

        # Determine overall status
        if all([health_status['qdrant_connection'], health_status['validation_engine'], health_status['metrics_calculator']]):
            health_status['overall_status'] = 'healthy'
        elif any([health_status['qdrant_connection'], health_status['validation_engine'], health_status['metrics_calculator']]):
            health_status['overall_status'] = 'degraded'
        else:
            health_status['overall_status'] = 'unavailable'

        return health_status

    def run_health_monitoring_check(self) -> Dict[str, Any]:
        """
        Run a comprehensive health monitoring check
        """
        # Get pipeline health
        pipeline_health = self.check_pipeline_health()

        # Additional metrics
        try:
            vector_count = self.qdrant_client.count_vectors()
            pipeline_health['vector_count'] = vector_count
        except Exception as e:
            pipeline_health['vector_count'] = 0
            pipeline_health['details']['vector_count_error'] = str(e)

        # Performance metrics
        try:
            import time
            start_time = time.time()
            test_result = self.test_basic_retrieval("performance test query")
            response_time = time.time() - start_time

            pipeline_health['response_time'] = response_time
            pipeline_health['performance_status'] = 'good' if response_time < 2.0 else 'slow'
        except Exception as e:
            pipeline_health['response_time'] = None
            pipeline_health['performance_status'] = 'error'
            pipeline_health['details']['performance_error'] = str(e)

        return pipeline_health

    def track_performance_metrics(self, operation: str, execution_time: float, success: bool = True) -> None:
        """
        Track performance metrics for operations
        """
        # In a real implementation, this would log to a metrics database or monitoring system
        # For now, we'll just log to the standard logger
        self.logger.info(f"Performance metric - Operation: {operation}, Time: {execution_time:.4f}s, Success: {success}")

    def check_performance_thresholds(self, response_time: float, threshold: float = 2.0) -> Dict[str, Any]:
        """
        Check if performance is within acceptable thresholds
        """
        is_within_threshold = response_time <= threshold
        alert_level = "info" if is_within_threshold else "warning"

        if not is_within_threshold:
            self.logger.warning(f"Performance threshold exceeded: {response_time:.4f}s > {threshold}s")

        return {
            "within_threshold": is_within_threshold,
            "response_time": response_time,
            "threshold": threshold,
            "alert_level": alert_level
        }

    def generate_performance_alert(self, metric_name: str, current_value: float, threshold: float,
                                  alert_type: str = "threshold") -> Dict[str, Any]:
        """
        Generate a performance alert
        """
        is_alert = current_value > threshold if alert_type == "upper" else current_value < threshold
        alert_level = "critical" if is_alert else "info"

        alert = {
            "metric": metric_name,
            "current_value": current_value,
            "threshold": threshold,
            "alert_type": alert_type,
            "is_alert": is_alert,
            "alert_level": alert_level,
            "timestamp": time.time()
        }

        if is_alert:
            self.logger.critical(f"Performance alert: {metric_name} {current_value} exceeds threshold {threshold}")

        return alert

    def generate_validation_report(self, validation_results: List[ValidationResult],
                                  report_title: str = "Validation Report") -> Dict[str, Any]:
        """
        Generate a comprehensive validation report
        """
        if not validation_results:
            return {
                "title": report_title,
                "summary": {"total_validations": 0},
                "details": [],
                "timestamp": time.time(),
                "status": "no_data"
            }

        # Calculate summary metrics
        total_validations = len(validation_results)
        passed_validations = sum(1 for result in validation_results if result.status == "pass")
        partial_validations = sum(1 for result in validation_results if result.status == "partial")
        failed_validations = sum(1 for result in validation_results if result.status == "fail")

        total_chunks = sum(len(result.retrieved_chunks) for result in validation_results)
        avg_precision = sum(result.validation_metrics.precision for result in validation_results) / total_validations
        avg_recall = sum(result.validation_metrics.recall for result in validation_results) / total_validations
        avg_f1 = sum(result.validation_metrics.f1_score for result in validation_results) / total_validations
        avg_latency = sum(result.validation_metrics.latency for result in validation_results) / total_validations
        avg_relevance = sum(result.validation_metrics.relevance_score for result in validation_results) / total_validations

        # Identify any issues
        issues = []
        for result in validation_results:
            if result.status == "fail":
                issues.append(f"Validation {result.id} failed")
            elif len(result.retrieved_chunks) == 0:
                issues.append(f"Validation {result.id} returned no results")

        report = {
            "title": report_title,
            "summary": {
                "total_validations": total_validations,
                "passed": passed_validations,
                "partial": partial_validations,
                "failed": failed_validations,
                "success_rate": passed_validations / total_validations if total_validations > 0 else 0,
                "total_retrieved_chunks": total_chunks,
                "avg_precision": avg_precision,
                "avg_recall": avg_recall,
                "avg_f1_score": avg_f1,
                "avg_latency": avg_latency,
                "avg_relevance_score": avg_relevance
            },
            "details": [
                {
                    "id": result.id,
                    "query_id": result.query_id,
                    "status": result.status,
                    "retrieved_chunks_count": len(result.retrieved_chunks),
                    "precision": result.validation_metrics.precision,
                    "recall": result.validation_metrics.recall,
                    "f1_score": result.validation_metrics.f1_score,
                    "latency": result.validation_metrics.latency,
                    "relevance_score": result.validation_metrics.relevance_score
                }
                for result in validation_results
            ],
            "issues": issues,
            "timestamp": time.time(),
            "status": "completed"
        }

        return report

    def generate_health_report(self) -> Dict[str, Any]:
        """
        Generate a health report for the validation pipeline
        """
        health_status = self.run_health_monitoring_check()

        report = {
            "title": "Pipeline Health Report",
            "status": health_status.get('overall_status', 'unknown'),
            "timestamp": time.time(),
            "health_details": health_status,
            "recommendations": []
        }

        # Add recommendations based on health status
        if health_status.get('overall_status') == 'unavailable':
            report['recommendations'].append("Critical: Pipeline is unavailable. Check all components.")
        elif health_status.get('overall_status') == 'degraded':
            report['recommendations'].append("Warning: Pipeline is degraded. Some components may be failing.")
        else:
            report['recommendations'].append("Pipeline is healthy. All components operational.")

        # Add performance recommendations
        response_time = health_status.get('response_time')
        if response_time and response_time > 2.0:
            report['recommendations'].append(f"Performance: Response time ({response_time:.2f}s) exceeds optimal threshold (2.0s). Consider optimization.")
        elif response_time:
            report['recommendations'].append(f"Performance: Response time ({response_time:.2f}s) is within acceptable range.")

        return report

    def start_continuous_monitoring(self, interval: int = 300) -> None:  # Default to 5 minutes
        """
        Start continuous monitoring of the pipeline
        In a real implementation, this would run in a background thread or scheduled task
        """
        import threading
        import time

        def monitoring_loop():
            while True:
                try:
                    # Run health check
                    health_report = self.run_health_monitoring_check()

                    # Log health status
                    self.logger.info(f"Continuous monitoring - Status: {health_report.get('overall_status', 'unknown')}, "
                                   f"Response time: {health_report.get('response_time', 'N/A')}s")

                    # Generate alerts if needed
                    response_time = health_report.get('response_time')
                    if response_time and response_time > 2.0:
                        alert = self.generate_performance_alert(
                            "response_time", response_time, 2.0, "upper"
                        )
                        if alert["is_alert"]:
                            self.logger.critical(f"Performance alert: {alert}")

                    # Sleep for the specified interval
                    time.sleep(interval)
                except Exception as e:
                    self.logger.error(f"Error in continuous monitoring: {e}")
                    time.sleep(interval)  # Continue monitoring even if there's an error

        # Start monitoring in a background thread
        monitoring_thread = threading.Thread(target=monitoring_loop, daemon=True)
        monitoring_thread.start()
        self.logger.info(f"Started continuous monitoring with {interval}s interval")

    def run_continuous_validation(self, queries: List[str], interval: int = 300) -> None:
        """
        Run continuous validation with a set of test queries
        In a real implementation, this would run in a background thread or scheduled task
        """
        import threading
        import time

        def validation_loop():
            while True:
                try:
                    # Run validation on each query
                    results = []
                    for query in queries:
                        result = self.test_basic_retrieval(query)
                        results.append(result)

                        # Track performance
                        self.track_performance_metrics(
                            f"validation_query_{query[:20]}",
                            result.execution_time,
                            result.status != "fail"
                        )

                    # Generate validation report
                    report = self.generate_validation_report(results, "Continuous Validation Report")
                    self.logger.info(f"Continuous validation completed: {report['summary']['success_rate']*100:.1f}% success rate")

                    # Sleep for the specified interval
                    time.sleep(interval)
                except Exception as e:
                    self.logger.error(f"Error in continuous validation: {e}")
                    time.sleep(interval)  # Continue validation even if there's an error

        # Start validation in a background thread
        validation_thread = threading.Thread(target=validation_loop, daemon=True)
        validation_thread.start()
        self.logger.info(f"Started continuous validation with {interval}s interval")

    def collect_pipeline_metrics(self) -> Dict[str, Any]:
        """
        Collect various metrics for ongoing pipeline assessment
        """
        # Get current health status
        health_status = self.run_health_monitoring_check()

        # Collect metrics about the validation process
        metrics = {
            "timestamp": time.time(),
            "health_status": health_status.get('overall_status', 'unknown'),
            "qdrant_connection": health_status.get('qdrant_connection', False),
            "vector_count": health_status.get('vector_count', 0),
            "response_time": health_status.get('response_time', 0),
            "performance_status": health_status.get('performance_status', 'unknown'),
            "validation_engine_healthy": health_status.get('validation_engine', False),
            "metrics_calculator_healthy": health_status.get('metrics_calculator', False)
        }

        # Add metrics from Qdrant client
        try:
            collection_info = self.qdrant_client.get_collection_info()
            if collection_info:
                metrics["collection_config"] = {
                    "vectors_count": collection_info.vectors_count if hasattr(collection_info, 'vectors_count') else None,
                    "indexed_vectors_count": collection_info.indexed_vectors_count if hasattr(collection_info, 'indexed_vectors_count') else None
                }
        except Exception as e:
            self.logger.warning(f"Could not get collection info: {e}")
            metrics["collection_config"] = None

        return metrics

    def aggregate_metrics_over_time(self, time_window_hours: int = 24) -> Dict[str, Any]:
        """
        Aggregate metrics over a specified time window
        In a real implementation, this would query a time-series database
        For now, we'll just return a template structure
        """
        import datetime
        from collections import defaultdict

        # This is a simplified version - in a real implementation, this would query a database
        # with historical metrics data
        now = datetime.datetime.now()
        start_time = now - datetime.timedelta(hours=time_window_hours)

        # Return template structure for aggregated metrics
        aggregated = {
            "time_window": {
                "start": start_time.isoformat(),
                "end": now.isoformat(),
                "duration_hours": time_window_hours
            },
            "aggregated_metrics": {
                "average_response_time": 0.0,
                "average_success_rate": 0.0,
                "total_requests": 0,
                "error_count": 0,
                "peak_usage_time": None,
                "trend": "stable"  # or "improving", "degrading"
            },
            "health_summary": {
                "total_healthy_periods": 0,
                "total_unhealthy_periods": 0,
                "longest_healthy_streak": 0,
                "longest_unhealthy_streak": 0
            }
        }

        return aggregated

    def test_basic_retrieval(self, query_text: str) -> ValidationResult:
        """
        Test basic retrieval functionality
        """
        return self.validate_single_query(query_text=query_text)

    def validate_metadata_integrity(self, query_text: str) -> ValidationResult:
        """
        Validate that retrieved content has correct metadata
        """
        result = self.validate_single_query(query_text=query_text)

        # Check if all retrieved chunks have proper metadata
        metadata_integrity_issues = []
        for chunk in result.retrieved_chunks:
            if not chunk.source_document:
                metadata_integrity_issues.append(f"Chunk {chunk.id} missing source_document")
            if not chunk.metadata:
                metadata_integrity_issues.append(f"Chunk {chunk.id} missing metadata")

        # Add metadata integrity info to the result
        result.validation_metrics.relevance_score = 1.0 - (len(metadata_integrity_issues) / len(result.retrieved_chunks)) if result.retrieved_chunks else 1.0

        return result