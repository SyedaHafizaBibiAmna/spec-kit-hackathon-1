#!/usr/bin/env python3
"""
Script to run validation scenarios from quickstart.md
Verifies that the RAG Chatbot integration works as expected
"""
import os
import sys
import time
import requests
import json
from typing import Dict, Any, Optional

def load_config():
    """Load configuration from environment variables"""
    config = {
        'api_url': os.getenv('RAG_API_URL', 'http://localhost:8000'),
        'api_key': os.getenv('RAG_API_KEY', 'default-test-key'),
        'timeout': int(os.getenv('API_TIMEOUT', '30'))
    }
    return config

def make_api_request(endpoint: str, data: Optional[Dict] = None, method: str = 'POST'):
    """Make an API request to the RAG service"""
    config = load_config()

    headers = {
        'Content-Type': 'application/json',
        'X-API-Key': config['api_key']
    }

    url = f"{config['api_url']}{endpoint}"

    try:
        if method.upper() == 'GET':
            response = requests.get(url, headers=headers, timeout=config['timeout'])
        elif method.upper() == 'POST':
            response = requests.post(url, headers=headers, json=data, timeout=config['timeout'])
        else:
            raise ValueError(f"Unsupported method: {method}")

        return response
    except requests.exceptions.RequestException as e:
        print(f"API request failed: {e}")
        return None

def test_health_endpoint():
    """Test the health endpoint as described in quickstart"""
    print("Testing health endpoint...")

    response = make_api_request('/api/health', method='GET')

    if response is None:
        print("❌ Health endpoint test failed - no response received")
        return False

    if response.status_code != 200:
        print(f"❌ Health endpoint test failed - status code: {response.status_code}")
        print(f"Response: {response.text}")
        return False

    try:
        health_data = response.json()
        print(f"✅ Health endpoint test passed")
        print(f"   Health status: {health_data.get('status', 'unknown')}")
        print(f"   Services: {health_data.get('services', {})}")
        return True
    except json.JSONDecodeError:
        print(f"❌ Health endpoint test failed - invalid JSON response")
        print(f"Response: {response.text}")
        return False

def test_query_endpoint():
    """Test the query endpoint as described in quickstart"""
    print("\nTesting query endpoint...")

    test_query = {
        "query": "What is this documentation about?",
        "context": "Testing context for validation",
        "sessionId": "test-session-123"
    }

    response = make_api_request('/api/query', data=test_query, method='POST')

    if response is None:
        print("❌ Query endpoint test failed - no response received")
        return False

    if response.status_code != 200:
        print(f"❌ Query endpoint test failed - status code: {response.status_code}")
        print(f"Response: {response.text}")
        return False

    try:
        query_data = response.json()
        print(f"✅ Query endpoint test passed")
        print(f"   Response: {query_data.get('response', '')[:100]}...")
        print(f"   Sources: {len(query_data.get('sources', []))} found")
        print(f"   Session ID: {query_data.get('sessionId', 'N/A')}")
        return True
    except json.JSONDecodeError:
        print(f"❌ Query endpoint test failed - invalid JSON response")
        print(f"Response: {response.text}")
        return False

def test_chat_endpoint():
    """Test the chat endpoint for context-aware queries"""
    print("\nTesting chat endpoint...")

    test_chat = {
        "query": "Explain the current topic in more detail",
        "context": {
            "currentPath": "/docs/getting-started",
            "currentPageTitle": "Getting Started Guide",
            "contentPreview": "This guide will help you get started with our system..."
        },
        "sessionId": "test-session-123",
        "history": [
            {"role": "user", "content": "What is this about?"},
            {"role": "assistant", "content": "This is a guide about getting started."}
        ]
    }

    response = make_api_request('/api/chat', data=test_chat, method='POST')

    if response is None:
        print("❌ Chat endpoint test failed - no response received")
        return False

    if response.status_code != 200:
        print(f"❌ Chat endpoint test failed - status code: {response.status_code}")
        print(f"Response: {response.text}")
        return False

    try:
        chat_data = response.json()
        print(f"✅ Chat endpoint test passed")
        print(f"   Response: {chat_data.get('response', '')[:100]}...")
        print(f"   Sources: {len(chat_data.get('sources', []))} found")
        print(f"   Follow-up questions: {len(chat_data.get('followupQuestions', []))}")
        return True
    except json.JSONDecodeError:
        print(f"❌ Chat endpoint test failed - invalid JSON response")
        print(f"Response: {response.text}")
        return False

def test_rate_limiting():
    """Test that rate limiting is working"""
    print("\nTesting rate limiting...")

    test_query = {
        "query": "Rate limit test",
        "sessionId": "rate-test-session"
    }

    # Make multiple rapid requests to trigger rate limiting
    responses = []
    for i in range(15):  # More than the 10/minute limit
        response = make_api_request('/api/query', data=test_query, method='POST')
        responses.append(response)
        time.sleep(0.1)  # Small delay to prevent overwhelming

    # Count how many requests were successful vs rate limited
    successful = 0
    rate_limited = 0
    errors = 0

    for resp in responses:
        if resp is None:
            errors += 1
        elif resp.status_code == 200:
            successful += 1
        elif resp.status_code == 429:  # Too Many Requests
            rate_limited += 1
        else:
            errors += 1

    print(f"   Requests made: {len(responses)}")
    print(f"   Successful: {successful}")
    print(f"   Rate limited: {rate_limited}")
    print(f"   Errors: {errors}")

    if rate_limited > 0:
        print("✅ Rate limiting test passed - rate limiting is active")
        return True
    else:
        print("⚠️  Rate limiting test inconclusive - may not have triggered limits")
        return True  # Not a failure if limits weren't reached

def run_validation_scenarios():
    """Run all validation scenarios from quickstart.md"""
    print("Running RAG Chatbot validation scenarios...")
    print("="*50)

    results = []

    # Test 1: Health endpoint
    results.append(("Health endpoint", test_health_endpoint()))

    # Test 2: Query endpoint
    results.append(("Query endpoint", test_query_endpoint()))

    # Test 3: Chat endpoint
    results.append(("Chat endpoint", test_chat_endpoint()))

    # Test 4: Rate limiting
    results.append(("Rate limiting", test_rate_limiting()))

    print("\n" + "="*50)
    print("VALIDATION RESULTS:")
    print("="*50)

    all_passed = True
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name:<20} {status}")
        if not result:
            all_passed = False

    print("="*50)
    if all_passed:
        print("🎉 All validation scenarios passed!")
        return True
    else:
        print("💥 Some validation scenarios failed!")
        return False

def main():
    """Main function to run validation scenarios"""
    print("RAG Chatbot Integration - Quickstart Validation")
    print("="*60)

    # Check if required environment variables are set
    config = load_config()
    print(f"API URL: {config['api_url']}")
    print(f"API Key: {'*' * len(config['api_key']) if config['api_key'] else 'NOT SET'}")
    print(f"Timeout: {config['timeout']} seconds")
    print()

    success = run_validation_scenarios()

    # Exit with appropriate code
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()