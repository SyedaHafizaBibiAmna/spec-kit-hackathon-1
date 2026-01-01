"""
Example validation queries for testing the Vector Retrieval and Pipeline Validation system
"""

# Example single validation queries
EXAMPLE_SINGLE_QUERIES = [
    {
        "query_text": "What is the main concept discussed in chapter 1?",
        "expected_document_ids": ["ch1_concept_doc", "ch1_intro_doc"],
        "top_k": 5,
        "similarity_threshold": 0.7
    },
    {
        "query_text": "Explain the process described in neural networks?",
        "expected_document_ids": ["nn_process_doc", "ml_processes_doc"],
        "top_k": 3,
        "similarity_threshold": 0.6
    },
    {
        "query_text": "Describe the algorithms used in data science?",
        "expected_document_ids": ["ds_algorithms_doc", "ml_algorithms_doc"],
        "top_k": 4,
        "similarity_threshold": 0.65
    },
    {
        "query_text": "What are the key principles of software engineering?",
        "expected_document_ids": ["se_principles_doc", "software_engg_doc"],
        "top_k": 5,
        "similarity_threshold": 0.7
    },
    {
        "query_text": "How does vector similarity work in embeddings?",
        "expected_document_ids": ["vector_similarity_doc", "embeddings_basics_doc"],
        "top_k": 3,
        "similarity_threshold": 0.6
    },
    {
        "query_text": "What is the difference between supervised and unsupervised learning?",
        "expected_document_ids": ["supervised_vs_unsupervised_doc", "ml_types_doc"],
        "top_k": 4,
        "similarity_threshold": 0.7
    },
    {
        "query_text": "Explain the concept of overfitting in machine learning",
        "expected_document_ids": ["overfitting_concept_doc", "ml_problems_doc"],
        "top_k": 5,
        "similarity_threshold": 0.65
    },
    {
        "query_text": "What are the applications of natural language processing?",
        "expected_document_ids": ["nlp_applications_doc", "ai_applications_doc"],
        "top_k": 4,
        "similarity_threshold": 0.6
    },
    {
        "query_text": "How do transformers work in AI models?",
        "expected_document_ids": ["transformers_doc", "ai_architectures_doc"],
        "top_k": 3,
        "similarity_threshold": 0.7
    },
    {
        "query_text": "What is the role of attention mechanisms in neural networks?",
        "expected_document_ids": ["attention_mechanisms_doc", "neural_networks_doc"],
        "top_k": 5,
        "similarity_threshold": 0.65
    }
]

# Example batch validation queries
EXAMPLE_BATCH_QUERIES = [
    {
        "queries": EXAMPLE_SINGLE_QUERIES[:5],  # First 5 queries
        "batch_size": 3,
        "max_workers": 2
    },
    {
        "queries": EXAMPLE_SINGLE_QUERIES[5:8],  # Next 3 queries
        "batch_size": 2,
        "max_workers": 3
    },
    {
        "queries": EXAMPLE_SINGLE_QUERIES[8:],  # Last 2 queries
        "batch_size": 5,
        "max_workers": 1
    }
]

# Example pipeline validation requests
EXAMPLE_PIPELINE_VALIDATIONS = [
    {
        "num_samples": 10,
        "top_k": 5,
        "similarity_threshold": 0.7,
        "validation_type": "comprehensive"
    },
    {
        "num_samples": 25,
        "top_k": 3,
        "similarity_threshold": 0.6,
        "validation_type": "comprehensive"
    },
    {
        "num_samples": 5,
        "top_k": 4,
        "similarity_threshold": 0.65,
        "validation_type": "comprehensive"
    }
]

# Example validation queries for edge cases
EDGE_CASE_QUERIES = [
    {
        "query_text": "",  # Empty query - should trigger validation error
        "expected_document_ids": [],
        "top_k": 5,
        "similarity_threshold": 0.7
    },
    {
        "query_text": " ".join(["long query word"] * 2000),  # Extremely long query
        "expected_document_ids": ["any_doc"],
        "top_k": 5,
        "similarity_threshold": 0.7
    },
    {
        "query_text": "What is machine learning?",  # Valid query but no expected results
        "expected_document_ids": [],
        "top_k": 5,
        "similarity_threshold": 0.7
    },
    {
        "query_text": "This is a malformed query with <script>alert('xss')</script>",  # Malformed with potential injection
        "expected_document_ids": ["safe_doc"],
        "top_k": 5,
        "similarity_threshold": 0.7
    }
]

# Example validation queries with different configurations
CONFIG_VARIATION_QUERIES = [
    {
        "query_text": "What is deep learning?",
        "expected_document_ids": ["dl_intro_doc"],
        "top_k": 1,  # Low k value
        "similarity_threshold": 0.9  # High threshold
    },
    {
        "query_text": "What is deep learning?",
        "expected_document_ids": ["dl_intro_doc"],
        "top_k": 10,  # High k value
        "similarity_threshold": 0.3  # Low threshold
    },
    {
        "query_text": "What is deep learning?",
        "expected_document_ids": ["dl_intro_doc"],
        "top_k": 5,  # Default k value
        "similarity_threshold": 0.7  # Default threshold
    }
]

def get_example_queries_for_testing():
    """
    Returns a dictionary of example queries organized by validation type
    """
    return {
        "single_queries": EXAMPLE_SINGLE_QUERIES,
        "batch_queries": EXAMPLE_BATCH_QUERIES,
        "pipeline_validations": EXAMPLE_PIPELINE_VALIDATIONS,
        "edge_case_queries": EDGE_CASE_QUERIES,
        "config_variation_queries": CONFIG_VARIATION_QUERIES
    }

def print_example_queries():
    """
    Prints example queries in a readable format
    """
    examples = get_example_queries_for_testing()

    print("=== EXAMPLE VALIDATION QUERIES FOR TESTING ===\n")

    print("1. SINGLE QUERIES (typical validation scenarios):")
    for i, query in enumerate(examples["single_queries"][:3]):  # Show first 3
        print(f"  {i+1}. Query: '{query['query_text'][:50]}...'")
        print(f"     Expected Docs: {query['expected_document_ids']}")
        print(f"     Top-K: {query['top_k']}, Threshold: {query['similarity_threshold']}")
    print(f"     ... and {len(examples['single_queries']) - 3} more queries\n")

    print("2. BATCH QUERIES (multiple queries in single request):")
    for i, batch in enumerate(examples["batch_queries"]):
        print(f"  {i+1}. Batch with {len(batch['queries'])} queries")
        print(f"     Batch size: {batch['batch_size']}, Workers: {batch['max_workers']}")
    print()

    print("3. PIPELINE VALIDATIONS (comprehensive system validation):")
    for i, validation in enumerate(examples["pipeline_validations"]):
        print(f"  {i+1}. {validation['num_samples']} samples, top-{validation['top_k']}, threshold {validation['similarity_threshold']}")
    print()

    print("4. EDGE CASE QUERIES (error handling scenarios):")
    for i, query in enumerate(examples["edge_case_queries"]):
        print(f"  {i+1}. Edge case: '{query['query_text'][:30]}{'...' if len(query['query_text']) > 30 else ''}'")
    print()

    print("5. CONFIG VARIATION QUERIES (different parameter combinations):")
    for i, query in enumerate(examples["config_variation_queries"]):
        print(f"  {i+1}. k={query['top_k']}, threshold={query['similarity_threshold']}: '{query['query_text']}'")


if __name__ == "__main__":
    print_example_queries()