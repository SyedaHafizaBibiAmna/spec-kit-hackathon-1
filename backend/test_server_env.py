import os
from dotenv import load_dotenv

# Simulate how the server loads environment
load_dotenv()

print("COHERE_API_KEY from os.getenv():", repr(os.getenv('COHERE_API_KEY')))
print("QDRANT_URL from os.getenv():", repr(os.getenv('QDRANT_URL')))
print("QDRANT_API_KEY from os.getenv():", repr(os.getenv('QDRANT_API_KEY')))

# Test the exact condition from the RAG service
cohere_api_key = os.getenv('COHERE_API_KEY')
qdrant_url = os.getenv('QDRANT_URL')
qdrant_api_key = os.getenv('QDRANT_API_KEY')

print("\nTesting condition components:")
print(f"not cohere_api_key: {not cohere_api_key}")
print(f"'your_' in cohere_api_key: {'your_' in (cohere_api_key or '')}")
print(f"not qdrant_url: {not qdrant_url}")
print(f"'your_' in qdrant_url: {'your_' in (qdrant_url or '')}")
print(f"not qdrant_api_key: {not qdrant_api_key}")
print(f"'your_' in qdrant_api_key: {'your_' in (qdrant_api_key or '')}")

condition = (not cohere_api_key or 'your_' in cohere_api_key or
             not qdrant_url or 'your_' in qdrant_url or
             not qdrant_api_key or 'your_' in qdrant_api_key)

print(f"\nFull condition result: {condition}")
print(f"Should use real API: {not condition}")