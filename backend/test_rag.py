import asyncio
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Test the condition logic directly
cohere_api_key = os.getenv('COHERE_API_KEY')
qdrant_url = os.getenv('QDRANT_URL')
qdrant_api_key = os.getenv('QDRANT_API_KEY')

print("Environment variables:")
print(f"COHERE_API_KEY: {cohere_api_key is not None}")
print(f"QDRANT_URL: {qdrant_url is not None}")
print(f"QDRANT_API_KEY: {qdrant_api_key is not None}")

# Test the condition as it appears in the code
condition = (not cohere_api_key or 'your_' in cohere_api_key or
             not qdrant_url or 'your_' in qdrant_url or
             not qdrant_api_key or 'your_' in qdrant_api_key)

print(f"\nCondition result: {condition}")
print(f"Should use real API: {not condition}")

# Now test the actual RAG service
from src.services.rag_service import RAGService

async def test_rag_service():
    rag_service = RAGService()

    # Test the query processing
    result = await rag_service.process_query(
        query_text="test query",
        context={"url": "http://localhost:3000", "path": "/", "title": "Test Page"}
    )

    print(f"\nRAG Service result: {result['response'][:100]}...")
    print(f"Sources retrieved: {len(result['sources'])}")

# Run the test
asyncio.run(test_rag_service())