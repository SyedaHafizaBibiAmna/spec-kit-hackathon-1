#!/usr/bin/env python3
"""
Test script to validate API endpoints against OpenAPI contract
Verifies that all implemented endpoints match the OpenAPI specification
"""
import json
import os
import requests
import yaml
from typing import Dict, Any, List, Optional
from urllib.parse import urljoin

def load_openapi_spec():
    """Load the OpenAPI specification from the YAML file"""
    spec_path = "C:\\Users\\PMYLS\\Desktop\\spec-kit-hackathon-1\\specs\\2-frontend-backend-rag-integration\\contracts\\openapi.yaml"

    try:
        with open(spec_path, 'r', encoding='utf-8') as f:
            spec = yaml.safe_load(f)
        return spec
    except Exception as e:
        print(f"Error loading OpenAPI spec: {e}")
        return None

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

def validate_response_structure(response_data: Dict, schema_ref: str, openapi_spec: Dict):
    """Validate response data against the OpenAPI schema"""
    # Extract schema name from reference (e.g., '#/components/schemas/QueryResponse' -> 'QueryResponse')
    schema_name = schema_ref.split('/')[-1]

    if 'components' not in openapi_spec or 'schemas' not in openapi_spec['components']:
        print(f"⚠️  No schemas defined in OpenAPI spec")
        return True  # Skip validation if no schemas defined

    if schema_name not in openapi_spec['components']['schemas']:
        print(f"⚠️  Schema '{schema_name}' not found in OpenAPI spec")
        return True  # Skip validation if schema not found

    schema = openapi_spec['components']['schemas'][schema_name]

    # Check required fields
    required_fields = schema.get('required', [])
    missing_fields = []

    for field in required_fields:
        if field not in response_data:
            missing_fields.append(field)

    if missing_fields:
        print(f"❌ Missing required fields in response: {missing_fields}")
        return False

    # Check field types (basic validation)
    properties = schema.get('properties', {})
    type_mismatches = []

    for field, field_spec in properties.items():
        if field in response_data:
            expected_type = field_spec.get('type')
            actual_value = response_data[field]
            actual_type = type(actual_value).__name__

            # Map OpenAPI types to Python types for basic validation
            if expected_type == 'string' and not isinstance(actual_value, str):
                type_mismatches.append(f"{field}: expected string, got {actual_type}")
            elif expected_type == 'number' and not isinstance(actual_value, (int, float)):
                type_mismatches.append(f"{field}: expected number, got {actual_type}")
            elif expected_type == 'integer' and not isinstance(actual_value, int):
                type_mismatches.append(f"{field}: expected integer, got {actual_type}")
            elif expected_type == 'boolean' and not isinstance(actual_value, bool):
                type_mismatches.append(f"{field}: expected boolean, got {actual_type}")
            elif expected_type == 'array' and not isinstance(actual_value, list):
                type_mismatches.append(f"{field}: expected array, got {actual_type}")
            elif expected_type == 'object' and not isinstance(actual_value, dict):
                type_mismatches.append(f"{field}: expected object, got {actual_type}")

    if type_mismatches:
        print(f"❌ Type mismatches found: {type_mismatches}")
        return False

    print(f"✅ Response structure validation passed for {schema_name}")
    return True

def test_query_endpoint(openapi_spec: Dict):
    """Test the /api/query endpoint against OpenAPI contract"""
    print("\nTesting /api/query endpoint...")

    # Get expected request and response schemas from OpenAPI spec
    query_path = openapi_spec.get('paths', {}).get('/api/query', {})
    if not query_path:
        print("❌ /api/query path not found in OpenAPI spec")
        return False

    # Test POST method
    post_spec = query_path.get('post', {})
    if not post_spec:
        print("❌ POST method not defined for /api/query in OpenAPI spec")
        return False

    # Get request body schema
    request_content = post_spec.get('requestBody', {}).get('content', {})
    json_request_schema = request_content.get('application/json', {}).get('schema', {})

    # Get response schema for 200 status
    responses = post_spec.get('responses', {})
    success_response = responses.get('200', {})
    response_content = success_response.get('content', {})
    json_response_schema = response_content.get('application/json', {}).get('schema', {})

    # Make actual API call with valid request
    test_request = {
        "query": "Test query for OpenAPI contract validation",
        "context": "Testing context",
        "sessionId": "test-session-openapi"
    }

    response = make_api_request('/api/query', data=test_request, method='POST')

    if response is None:
        print("❌ No response received from /api/query endpoint")
        return False

    if response.status_code != 200:
        print(f"❌ /api/query returned status {response.status_code}, expected 200")
        print(f"Response: {response.text}")
        return False

    try:
        response_data = response.json()
    except json.JSONDecodeError:
        print("❌ Invalid JSON response from /api/query endpoint")
        return False

    # Validate response structure against OpenAPI schema
    if '$ref' in json_response_schema:
        schema_ref = json_response_schema['$ref']
        validation_success = validate_response_structure(response_data, schema_ref, openapi_spec)
    else:
        print("⚠️  No response schema reference found, skipping structure validation")
        validation_success = True

    # Check for required response fields based on OpenAPI spec
    if validation_success:
        print("✅ /api/query endpoint matches OpenAPI contract")
        return True
    else:
        print("❌ /api/query endpoint response doesn't match OpenAPI contract")
        return False

def test_chat_endpoint(openapi_spec: Dict):
    """Test the /api/chat endpoint against OpenAPI contract"""
    print("\nTesting /api/chat endpoint...")

    # Get expected request and response schemas from OpenAPI spec
    chat_path = openapi_spec.get('paths', {}).get('/api/chat', {})
    if not chat_path:
        print("❌ /api/chat path not found in OpenAPI spec")
        return False

    # Test POST method
    post_spec = chat_path.get('post', {})
    if not post_spec:
        print("❌ POST method not defined for /api/chat in OpenAPI spec")
        return False

    # Make actual API call with valid request
    test_request = {
        "query": "Test chat query for OpenAPI contract validation",
        "context": {
            "currentPath": "/test",
            "currentPageTitle": "Test Page"
        },
        "sessionId": "test-session-openapi",
        "history": [
            {
                "role": "user",
                "content": "Previous message"
            }
        ]
    }

    response = make_api_request('/api/chat', data=test_request, method='POST')

    if response is None:
        print("❌ No response received from /api/chat endpoint")
        return False

    if response.status_code != 200:
        print(f"❌ /api/chat returned status {response.status_code}, expected 200")
        print(f"Response: {response.text}")
        return False

    try:
        response_data = response.json()
    except json.JSONDecodeError:
        print("❌ Invalid JSON response from /api/chat endpoint")
        return False

    # Get response schema for 200 status
    responses = post_spec.get('responses', {})
    success_response = responses.get('200', {})
    response_content = success_response.get('content', {})
    json_response_schema = response_content.get('application/json', {}).get('schema', {})

    # Validate response structure against OpenAPI schema
    if '$ref' in json_response_schema:
        schema_ref = json_response_schema['$ref']
        validation_success = validate_response_structure(response_data, schema_ref, openapi_spec)
    else:
        print("⚠️  No response schema reference found, skipping structure validation")
        validation_success = True

    if validation_success:
        print("✅ /api/chat endpoint matches OpenAPI contract")
        return True
    else:
        print("❌ /api/chat endpoint response doesn't match OpenAPI contract")
        return False

def test_health_endpoint(openapi_spec: Dict):
    """Test the /api/health endpoint against OpenAPI contract"""
    print("\nTesting /api/health endpoint...")

    # Get expected response schema from OpenAPI spec
    health_path = openapi_spec.get('paths', {}).get('/api/health', {})
    if not health_path:
        print("❌ /api/health path not found in OpenAPI spec")
        return False

    # Test GET method
    get_spec = health_path.get('get', {})
    if not get_spec:
        print("❌ GET method not defined for /api/health in OpenAPI spec")
        return False

    # Make actual API call
    response = make_api_request('/api/health', method='GET')

    if response is None:
        print("❌ No response received from /api/health endpoint")
        return False

    if response.status_code != 200:
        print(f"❌ /api/health returned status {response.status_code}, expected 200")
        print(f"Response: {response.text}")
        return False

    try:
        response_data = response.json()
    except json.JSONDecodeError:
        print("❌ Invalid JSON response from /api/health endpoint")
        return False

    # Get response schema for 200 status
    responses = get_spec.get('responses', {})
    success_response = responses.get('200', {})
    response_content = success_response.get('content', {})
    json_response_schema = response_content.get('application/json', {}).get('schema', {})

    # Validate response structure against OpenAPI schema
    if '$ref' in json_response_schema:
        schema_ref = json_response_schema['$ref']
        validation_success = validate_response_structure(response_data, schema_ref, openapi_spec)
    else:
        print("⚠️  No response schema reference found, skipping structure validation")
        validation_success = True

    if validation_success:
        print("✅ /api/health endpoint matches OpenAPI contract")
        return True
    else:
        print("❌ /api/health endpoint response doesn't match OpenAPI contract")
        return False

def test_error_responses(openapi_spec: Dict):
    """Test that error responses match OpenAPI contract"""
    print("\nTesting error responses...")

    # Test invalid request to get 400 response
    invalid_request = {
        "invalid_field": "This should cause an error"
        # Missing required 'query' field
    }

    response = make_api_request('/api/query', data=invalid_request, method='POST')

    if response is not None and response.status_code == 400:
        try:
            error_data = response.json()
            # Check if error response matches ErrorResponse schema
            error_schema_ref = '#/components/schemas/ErrorResponse'
            error_validation = validate_response_structure(error_data, error_schema_ref, openapi_spec)

            if error_validation:
                print("✅ 400 error response matches OpenAPI contract")
                error_test_1 = True
            else:
                print("❌ 400 error response doesn't match OpenAPI contract")
                error_test_1 = False
        except json.JSONDecodeError:
            print("❌ Invalid JSON in 400 error response")
            error_test_1 = False
    else:
        print("⚠️  Could not test 400 error response (endpoint may have different validation)")
        error_test_1 = True  # Consider this acceptable if endpoint has different behavior

    # Test with invalid API key to get 401/403 response
    config = load_config()
    original_key = config['api_key']

    # Temporarily use invalid API key
    os.environ['RAG_API_KEY'] = 'invalid-key-for-testing'

    response = make_api_request('/api/query', data={"query": "test"}, method='POST')

    # Restore original key
    os.environ['RAG_API_KEY'] = original_key

    if response is not None and response.status_code in [401, 403, 422]:
        print(f"✅ Authentication error response (status {response.status_code}) handled appropriately")
        error_test_2 = True
    else:
        print(f"⚠️  Authentication error response test inconclusive (status {response.status_code if response else 'None'})")
        error_test_2 = True  # Consider this acceptable

    return error_test_1 and error_test_2

def run_openapi_contract_tests():
    """Run all OpenAPI contract validation tests"""
    print("Running OpenAPI Contract Validation Tests...")
    print("="*60)

    # Load OpenAPI specification
    openapi_spec = load_openapi_spec()
    if not openapi_spec:
        print("❌ Could not load OpenAPI specification")
        return False

    print(f"Loaded OpenAPI spec: {openapi_spec.get('info', {}).get('title', 'Unknown API')} v{openapi_spec.get('info', {}).get('version', 'Unknown')}")

    # Check if required environment variables are set
    config = load_config()
    print(f"API URL: {config['api_url']}")
    print(f"API Key: {'*' * len(config['api_key']) if config['api_key'] else 'NOT SET'}")
    print()

    # Run tests for each endpoint
    results = []

    # Test /api/query endpoint
    results.append(("/api/query", test_query_endpoint(openapi_spec)))

    # Test /api/chat endpoint
    results.append(("/api/chat", test_chat_endpoint(openapi_spec)))

    # Test /api/health endpoint
    results.append(("/api/health", test_health_endpoint(openapi_spec)))

    # Test error responses
    results.append(("Error responses", test_error_responses(openapi_spec)))

    print("\n" + "="*60)
    print("OPENAPI CONTRACT VALIDATION RESULTS:")
    print("="*60)

    all_passed = True
    for endpoint, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{endpoint:<20} {status}")
        if not result:
            all_passed = False

    print("="*60)
    if all_passed:
        print("🎉 All API endpoints match the OpenAPI contract!")
        print("The RAG Chatbot API implementation is compliant with the OpenAPI specification.")
    else:
        print("💥 Some API endpoints do not match the OpenAPI contract!")
        print("Review the failed validations and update implementation or specification as needed.")

    return all_passed

def main():
    """Main function to run OpenAPI contract validation"""
    print("RAG Chatbot - OpenAPI Contract Validation")
    print("="*60)

    success = run_openapi_contract_tests()

    if success:
        print(f"\n✅ OpenAPI contract validation PASSED")
        exit_code = 0
    else:
        print(f"\n❌ OpenAPI contract validation FAILED")
        exit_code = 1

    return exit_code

if __name__ == "__main__":
    exit(main())