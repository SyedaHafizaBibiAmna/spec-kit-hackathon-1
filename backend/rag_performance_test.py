#!/usr/bin/env python3
"""
Performance testing script for RAG Chatbot API under load conditions
Tests the system's performance when handling multiple concurrent requests
"""

import asyncio
import time
import aiohttp
import argparse
from typing import List, Dict, Any
import statistics
import json
from dataclasses import dataclass
import os


@dataclass
class PerformanceResult:
    """Class to hold performance test results"""
    endpoint: str
    requests_sent: int
    successful_requests: int
    failed_requests: int
    total_time: float
    avg_response_time: float
    min_response_time: float
    max_response_time: float
    p95_response_time: float
    p99_response_time: float
    requests_per_second: float
    throughput_per_second: float
    error_rate: float
    response_times: List[float]


class RAGPerformanceTester:
    """Performance testing class for the RAG Chatbot API"""

    def __init__(self, base_url: str = "http://localhost:8000", api_key: str = "default-test-key"):
        self.base_url = base_url.rstrip('/')
        self.api_key = api_key

    async def make_request(self, session: aiohttp.ClientSession, endpoint: str, data: Dict[str, Any], method: str = 'POST') -> float:
        """Make a single API request and return response time"""
        start_time = time.time()
        headers = {
            'Content-Type': 'application/json',
            'X-API-Key': self.api_key
        }
        try:
            if method == 'GET':
                async with session.get(f"{self.base_url}{endpoint}", headers=headers) as response:
                    await response.text()  # Read the response to complete the request
                    return time.time() - start_time
            else:
                async with session.post(f"{self.base_url}{endpoint}", json=data, headers=headers) as response:
                    await response.text()  # Read the response to complete the request
                    return time.time() - start_time
        except Exception as e:
            print(f"Request to {endpoint} failed: {e}")
            return -1  # Indicate failure

    async def run_load_test(
        self,
        endpoint: str,
        num_requests: int,
        concurrency: int,
        request_data: Dict[str, Any],
        method: str = 'POST'
    ) -> PerformanceResult:
        """Run a load test with specified parameters"""
        connector = aiohttp.TCPConnector(limit=concurrency)
        timeout = aiohttp.ClientTimeout(total=30)  # 30 second timeout

        async with aiohttp.ClientSession(connector=connector, timeout=timeout) as session:
            semaphore = asyncio.Semaphore(concurrency)

            async def make_request():
                async with semaphore:
                    return await self.make_request(session, endpoint, request_data, method)

            # Start timer
            test_start_time = time.time()

            # Create and run all requests concurrently
            tasks = [make_request() for _ in range(num_requests)]
            response_times = await asyncio.gather(*tasks)

            # Calculate test duration
            total_time = time.time() - test_start_time

            # Filter out failed requests (-1 values)
            successful_times = [t for t in response_times if t > 0]
            failed_count = len(response_times) - len(successful_times)

            if successful_times:
                avg_time = statistics.mean(successful_times)
                min_time = min(successful_times)
                max_time = max(successful_times)

                # Calculate percentiles
                sorted_times = sorted(successful_times)
                p95_idx = int(0.95 * len(sorted_times))
                p99_idx = int(0.99 * len(sorted_times))

                p95_time = sorted_times[min(p95_idx, len(sorted_times) - 1)] if sorted_times else 0
                p99_time = sorted_times[min(p99_idx, len(sorted_times) - 1)] if sorted_times else 0

                requests_per_sec = len(successful_times) / total_time
                throughput_per_sec = len(response_times) / total_time
                error_rate = failed_count / len(response_times)
            else:
                # All requests failed
                avg_time = min_time = max_time = p95_time = p99_time = 0
                requests_per_sec = throughput_per_sec = 0
                error_rate = 1.0

            return PerformanceResult(
                endpoint=endpoint,
                requests_sent=num_requests,
                successful_requests=len(successful_times),
                failed_requests=failed_count,
                total_time=total_time,
                avg_response_time=avg_time,
                min_response_time=min_time,
                max_response_time=max_time,
                p95_response_time=p95_time,
                p99_response_time=p99_time,
                requests_per_second=requests_per_sec,
                throughput_per_second=throughput_per_sec,
                error_rate=error_rate,
                response_times=successful_times
            )

    async def run_query_endpoint_tests(self) -> List[PerformanceResult]:
        """Run performance tests for the query endpoint"""
        print("Running Query Endpoint Performance Tests...")

        results = []

        # Single user test
        query_data = {
            "query": "What is the RAG Chatbot system?",
            "sessionId": "perf-test-session-1"
        }

        single_result = await self.run_load_test(
            endpoint="/api/query",
            num_requests=10,
            concurrency=1,
            request_data=query_data
        )
        results.append(single_result)
        print_performance_results(single_result, "Query Endpoint - Single User")

        # Concurrent user test
        concurrent_result = await self.run_load_test(
            endpoint="/api/query",
            num_requests=50,
            concurrency=5,
            request_data=query_data
        )
        results.append(concurrent_result)
        print_performance_results(concurrent_result, "Query Endpoint - Concurrent Users (5 users)")

        # High load test
        high_load_result = await self.run_load_test(
            endpoint="/api/query",
            num_requests=100,
            concurrency=10,
            request_data=query_data
        )
        results.append(high_load_result)
        print_performance_results(high_load_result, "Query Endpoint - High Load (10 concurrent users)")

        return results

    async def run_chat_endpoint_tests(self) -> List[PerformanceResult]:
        """Run performance tests for the chat endpoint"""
        print("Running Chat Endpoint Performance Tests...")

        results = []

        # Single user test
        chat_data = {
            "query": "Explain the RAG system in detail",
            "context": {
                "currentPath": "/docs/performance-test",
                "currentPageTitle": "Performance Test Page"
            },
            "sessionId": "perf-test-session-2"
        }

        single_result = await self.run_load_test(
            endpoint="/api/chat",
            num_requests=10,
            concurrency=1,
            request_data=chat_data
        )
        results.append(single_result)
        print_performance_results(single_result, "Chat Endpoint - Single User")

        # Concurrent user test
        concurrent_result = await self.run_load_test(
            endpoint="/api/chat",
            num_requests=30,
            concurrency=5,
            request_data=chat_data
        )
        results.append(concurrent_result)
        print_performance_results(concurrent_result, "Chat Endpoint - Concurrent Users (5 users)")

        return results

    async def run_health_endpoint_tests(self) -> List[PerformanceResult]:
        """Run performance tests for the health endpoint"""
        print("Running Health Endpoint Performance Tests...")

        results = []

        # High throughput test (health checks are typically frequent)
        health_result = await self.run_load_test(
            endpoint="/api/health",
            num_requests=100,
            concurrency=10,
            request_data={},
            method='GET'
        )
        results.append(health_result)
        print_performance_results(health_result, "Health Endpoint - High Throughput (100 requests)")

        return results


def print_performance_results(result: PerformanceResult, test_name: str):
    """Print formatted performance results"""
    print(f"\n{'='*70}")
    print(f"PERFORMANCE TEST RESULTS: {test_name}")
    print(f"{'='*70}")
    print(f"Endpoint:             {result.endpoint}")
    print(f"Requests sent:        {result.requests_sent}")
    print(f"Successful:           {result.successful_requests}")
    print(f"Failed:               {result.failed_requests}")
    print(f"Total time:           {result.total_time:.2f}s")
    print(f"Error rate:           {result.error_rate:.2%}")
    print()

    print(f"Response Times:")
    print(f"  Average:            {result.avg_response_time:.3f}s")
    print(f"  Min:                {result.min_response_time:.3f}s")
    print(f"  Max:                {result.max_response_time:.3f}s")
    print(f"  P95:                {result.p95_response_time:.3f}s")
    print(f"  P99:                {result.p99_response_time:.3f}s")
    print()

    print(f"Throughput:")
    print(f"  Successful req/s:   {result.requests_per_second:.2f}")
    print(f"  Total req/s:        {result.throughput_per_second:.2f}")
    print(f"{'='*70}\n")


def evaluate_performance_results(results: List[PerformanceResult]):
    """Evaluate performance results against success criteria"""
    print("PERFORMANCE EVALUATION SUMMARY:")
    print("-" * 50)

    all_passed = True

    for result in results:
        print(f"\n{result.endpoint} Performance:")

        # Success rate should be high
        success_rate = result.successful_requests / result.requests_sent if result.requests_sent > 0 else 0
        success_rate_pass = success_rate >= 0.95  # 95% success rate threshold
        print(f"  Success Rate: {success_rate:.2%} {'✅' if success_rate_pass else '❌'}")

        # Average response time should be acceptable
        avg_time_pass = result.avg_response_time <= 5.0  # 5 seconds threshold
        print(f"  Avg Response Time: {result.avg_response_time:.3f}s {'✅' if avg_time_pass else '❌'}")

        # P95 response time should be acceptable
        p95_pass = result.p95_response_time <= 8.0  # 8 seconds threshold for 95% of requests
        print(f"  P95 Response Time: {result.p95_response_time:.3f}s {'✅' if p95_pass else '❌'}")

        # Error rate should be low
        error_rate_pass = result.error_rate <= 0.05  # 5% error rate threshold
        print(f"  Error Rate: {result.error_rate:.2%} {'✅' if error_rate_pass else '❌'}")

        if not (success_rate_pass and avg_time_pass and p95_pass and error_rate_pass):
            all_passed = False

    print(f"\n{'='*50}")
    if all_passed:
        print("🎉 All performance tests passed!")
        print("The RAG Chatbot API meets performance requirements under load.")
    else:
        print("⚠️  Some performance tests did not meet requirements.")
        print("Consider optimizing the system for better performance under load.")

    return all_passed


async def main():
    """Main function to run performance tests"""
    parser = argparse.ArgumentParser(description="Performance test for RAG Chatbot API")
    parser.add_argument("--url", default="http://localhost:8000", help="Base URL of the API")
    parser.add_argument("--api-key", default="default-test-key", help="API key for authentication")
    parser.add_argument("--quick", action="store_true", help="Run only quick tests")

    args = parser.parse_args()

    print("Starting RAG Chatbot API Performance Tests")
    print(f"Testing API at: {args.url}")
    print()

    tester = RAGPerformanceTester(args.url, args.api_key)

    # Run tests for all endpoints
    query_results = await tester.run_query_endpoint_tests()
    chat_results = await tester.run_chat_endpoint_tests()
    health_results = await tester.run_health_endpoint_tests()

    # Combine all results
    all_results = query_results + chat_results + health_results

    # Evaluate results
    success = evaluate_performance_results(all_results)

    # Summary
    print(f"\n{'='*50}")
    print("PERFORMANCE TEST SUMMARY")
    print(f"{'='*50}")

    total_requests = sum(r.requests_sent for r in all_results)
    total_successful = sum(r.successful_requests for r in all_results)
    overall_success_rate = total_successful / total_requests if total_requests > 0 else 0

    print(f"Total Requests: {total_requests}")
    print(f"Successful Requests: {total_successful}")
    print(f"Failed Requests: {total_requests - total_successful}")
    print(f"Overall Success Rate: {overall_success_rate:.2%}")

    max_response_time = max((r.max_response_time for r in all_results), default=0)
    print(f"Max Response Time: {max_response_time:.3f}s")

    if success:
        print(f"\n✅ Performance testing under load conditions PASSED")
    else:
        print(f"\n⚠️  Performance testing under load conditions showed some concerns")


if __name__ == "__main__":
    # Run the performance tests
    asyncio.run(main())