"""
Metrics calculator for vector validation
"""
from typing import List, Dict, Any, Optional
from .models import ValidationMetrics, RetrievedChunk
import time


class MetricsCalculator:
    """
    Calculator for validation metrics based on data-model.md
    """

    @staticmethod
    def calculate_precision(retrieved_chunks: List[RetrievedChunk], expected_ids: List[str]) -> float:
        """
        Calculate precision: proportion of retrieved documents that are relevant
        """
        if not retrieved_chunks:
            return 0.0

        relevant_retrieved = 0
        for chunk in retrieved_chunks:
            if chunk.id in expected_ids:
                relevant_retrieved += 1

        return relevant_retrieved / len(retrieved_chunks)

    @staticmethod
    def calculate_recall(retrieved_chunks: List[RetrievedChunk], expected_ids: List[str]) -> float:
        """
        Calculate recall: proportion of relevant documents that are retrieved
        """
        if not expected_ids:
            return 1.0  # If no expected results, recall is undefined, return 1

        relevant_retrieved = 0
        for chunk in retrieved_chunks:
            if chunk.id in expected_ids:
                relevant_retrieved += 1

        return relevant_retrieved / len(expected_ids)

    @staticmethod
    def calculate_f1_score(precision: float, recall: float) -> float:
        """
        Calculate F1 score as harmonic mean of precision and recall
        """
        if precision + recall == 0:
            return 0.0
        return 2 * (precision * recall) / (precision + recall)

    @staticmethod
    def calculate_mean_reciprocal_rank(retrieved_chunks: List[RetrievedChunk], expected_ids: List[str]) -> float:
        """
        Calculate Mean Reciprocal Rank (MRR)
        """
        for rank, chunk in enumerate(retrieved_chunks, 1):
            if chunk.id in expected_ids:
                return 1.0 / rank  # Return reciprocal of rank of first relevant result
        return 0.0  # No relevant results found

    @staticmethod
    def calculate_relevance_score(retrieved_chunks: List[RetrievedChunk], threshold: float = 0.7) -> float:
        """
        Calculate overall relevance score based on similarity scores
        """
        if not retrieved_chunks:
            return 0.0

        relevant_chunks = [chunk for chunk in retrieved_chunks if chunk.similarity_score >= threshold]
        return len(relevant_chunks) / len(retrieved_chunks)

    @staticmethod
    def calculate_validation_metrics(
        retrieved_chunks: List[RetrievedChunk],
        expected_ids: List[str],
        execution_time: float,
        num_queries: int = 1,
        threshold: float = 0.7
    ) -> ValidationMetrics:
        """
        Calculate all validation metrics
        """
        precision = MetricsCalculator.calculate_precision(retrieved_chunks, expected_ids)
        recall = MetricsCalculator.calculate_recall(retrieved_chunks, expected_ids)
        f1_score = MetricsCalculator.calculate_f1_score(precision, recall)
        mean_reciprocal_rank = MetricsCalculator.calculate_mean_reciprocal_rank(retrieved_chunks, expected_ids)
        relevance_score = MetricsCalculator.calculate_relevance_score(retrieved_chunks, threshold)

        # Calculate throughput (queries per second)
        throughput = num_queries / execution_time if execution_time > 0 else 0

        return ValidationMetrics(
            precision=precision,
            recall=recall,
            f1_score=f1_score,
            mean_reciprocal_rank=mean_reciprocal_rank,
            latency=execution_time,
            throughput=throughput,
            relevance_score=relevance_score
        )

    @staticmethod
    def calculate_similarity_threshold_metrics(
        retrieved_chunks: List[RetrievedChunk],
        threshold: float = 0.7
    ) -> Dict[str, Any]:
        """
        Calculate metrics based on similarity threshold
        """
        above_threshold = [chunk for chunk in retrieved_chunks if chunk.similarity_score >= threshold]
        avg_similarity = sum(chunk.similarity_score for chunk in retrieved_chunks) / len(retrieved_chunks) if retrieved_chunks else 0

        return {
            'threshold_ratio': len(above_threshold) / len(retrieved_chunks) if retrieved_chunks else 0,
            'avg_similarity': avg_similarity,
            'min_similarity': min(chunk.similarity_score for chunk in retrieved_chunks) if retrieved_chunks else 0,
            'max_similarity': max(chunk.similarity_score for chunk in retrieved_chunks) if retrieved_chunks else 0
        }