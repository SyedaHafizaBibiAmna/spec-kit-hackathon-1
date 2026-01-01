import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Get the environment variables as the RAG service would
cohere_api_key = os.getenv('COHERE_API_KEY')
qdrant_url = os.getenv('QDRANT_URL')
qdrant_api_key = os.getenv('QDRANT_API_KEY')

print("COHERE_API_KEY:", repr(cohere_api_key))
print("QDRANT_URL:", repr(qdrant_url))
print("QDRANT_API_KEY:", repr(qdrant_api_key))

print("\nChecking conditions (as used in the RAG service):")
print("not cohere_api_key:", not cohere_api_key)
print("'your_' in cohere_api_key:", 'your_' in (cohere_api_key or ''))
print("not qdrant_url:", not qdrant_url)
print("'your_' in qdrant_url:", 'your_' in (qdrant_url or ''))
print("not qdrant_api_key:", not qdrant_api_key)
print("'your_' in qdrant_api_key:", 'your_' in (qdrant_api_key or ''))

# Check the full condition as written in the code
condition = (not cohere_api_key or 'your_' in cohere_api_key or
             not qdrant_url or 'your_' in qdrant_url or
             not qdrant_api_key or 'your_' in qdrant_api_key)

print("\nFull condition result:", condition)
print("Should use real API:", not condition)

# Check if any of them might be None vs empty string
print(f"\nTypes: cohere_api_key={type(cohere_api_key)}, qdrant_url={type(qdrant_url)}, qdrant_api_key={type(qdrant_api_key)}")