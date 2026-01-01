"""
Data models for vector validation based on data-model.md
"""
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any
from datetime import datetime


@dataclass
class VectorEmbedding:
    """
    Represents a vector embedding of book content
    """
    id: str
    vector: List[float]
    metadata: Dict[str, Any]
    source_document: str
    content: str
    created_at: datetime = field(default_factory=datetime.now)

    def __post_init__(self):
        # Validation rules from data-model.md
        if not self.vector:
            raise ValueError("Vector must not be empty")
        if not self.id:
            raise ValueError("ID must be unique and not empty")
        if 'source_document' not in self.metadata:
            raise ValueError("Metadata must contain source document reference")


@dataclass
class RetrievedChunk:
    """
    Represents a chunk of content retrieved from the vector database
    """
    id: str
    content: str
    similarity_score: float
    source_document: str
    metadata: Dict[str, Any]
    position: int

    def __post_init__(self):
        # Validation rules from data-model.md
        if not (0 <= self.similarity_score <= 1):
            raise ValueError("Similarity score must be between 0 and 1")
        if not self.content:
            raise ValueError("Content must not be empty")
        # Note: source document validation would require checking against stored embeddings


@dataclass
class ValidationQuery:
    """
    Represents a validation query
    """
    id: str
    query_text: str
    expected_results: List[str]
    query_type: str
    created_at: datetime = field(default_factory=datetime.now)

    def __post_init__(self):
        # Validation rules from data-model.md
        if not self.query_text:
            raise ValueError("Query text must not be empty")
        valid_query_types = ['factual', 'conceptual', 'contextual']
        if self.query_type not in valid_query_types:
            raise ValueError(f"Query type must be one of {valid_query_types}")


@dataclass
class ValidationMetrics:
    """
    Represents calculated validation metrics
    """
    precision: float
    recall: float
    f1_score: float
    mean_reciprocal_rank: float
    latency: float
    throughput: float
    relevance_score: float

    def __post_init__(self):
        # Validation rules from data-model.md
        if not (0 <= self.precision <= 1):
            raise ValueError("Precision must be between 0 and 1")
        if not (0 <= self.recall <= 1):
            raise ValueError("Recall must be between 0 and 1")
        if not (0 <= self.f1_score <= 1):
            raise ValueError("F1 score must be between 0 and 1")
        if not (0 <= self.mean_reciprocal_rank <= 1):
            raise ValueError("Mean reciprocal rank must be between 0 and 1")
        if self.latency < 0:
            raise ValueError("Latency must be positive")
        if self.throughput < 0:
            raise ValueError("Throughput must be positive")
        if not (0 <= self.relevance_score <= 1):
            raise ValueError("Relevance score must be between 0 and 1")


@dataclass
class ValidationResult:
    """
    Represents the result of a validation operation
    """
    id: str
    query_id: str
    retrieved_chunks: List[RetrievedChunk]
    validation_metrics: ValidationMetrics
    execution_time: float
    status: str  # pass, fail, partial
    timestamp: datetime = field(default_factory=datetime.now)

    def __post_init__(self):
        # Validation rules from data-model.md
        if len(self.retrieved_chunks) == 0:
            raise ValueError("Must have at least one retrieved chunk")
        if self.execution_time < 0:
            raise ValueError("Execution time must be positive")
        valid_statuses = ['pass', 'fail', 'partial']
        if self.status not in valid_statuses:
            raise ValueError(f"Status must be one of {valid_statuses}")