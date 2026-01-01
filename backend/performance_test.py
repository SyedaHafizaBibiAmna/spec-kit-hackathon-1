#!/usr/bin/env python3
"""
Performance testing script for Vector Retrieval and Pipeline Validation API
Tests the system under load conditions to verify performance characteristics
"""

import asyncio
import time
import aiohttp
import argparse
from typing import List, Dict, Any
import statistics
import json
from dataclasses import dataclass


@dataclass
class PerformanceResult:
    """Class to hold performance test results"""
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


class PerformanceTester:
    """Performance testing class for the validation API"""

    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url.rstrip('/')

    async def single_validation_request(self, session: aiohttp.ClientSession, query_data: Dict[str, Any]) -> float:
        """Make a single validation request and return response time"""
        start_time = time.time()
        try:
            async with session.post(f"{self.base_url}/api/validation/single", json=query_data) as response:
                await response.text()  # Read the response to complete the request
                return time.time() - start_time
        except Exception as e:
            print(f"Request failed: {e}")
            return -1  # Indicate failure

    async def run_load_test(
        self,
        num_requests: int,
        concurrency: int,
        request_data: Dict[str, Any]
    ) -> PerformanceResult:
        """Run a load test with specified parameters"""
        connector = aiohttp.TCPConnector(limit=concurrency)
        timeout = aiohttp.ClientTimeout(total=30)  # 30 second timeout

        async with aiohttp.ClientSession(connector=connector, timeout=timeout) as session:
            semaphore = asyncio.Semaphore(concurrency)

            async def make_request():
                async with semaphore:
                    return await self.single_validation_request(session, request_data)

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

    async def run_single_user_test(self) -> PerformanceResult:
        """Run a test simulating a single user"""
        print("Running single user performance test...")

        query_data = {
            "query_text": "What is the main concept discussed in chapter 1?",
            "expected_document_ids": ["doc1", "doc2"],
            "top_k": 5,
            "similarity_threshold": 0.7
        }

        return await self.run_load_test(
            num_requests=10,
            concurrency=1,
            request_data=query_data
        )

    async def run_concurrent_test(self) -> PerformanceResult:
        """Run a test with multiple concurrent users"""
        print("Running concurrent user performance test...")

        query_data = {
            "query_text": "What is the main concept discussed in chapter 1?",
            "expected_document_ids": ["doc1", "doc2"],
            "top_k": 5,
            "similarity_threshold": 0.7
        }

        return await self.run_load_test(
            num_requests=50,
            concurrency=5,
            request_data=query_data
        )

    async def run_high_load_test(self) -> PerformanceResult:
        """Run a test with high load"""
        print("Running high load performance test...")

        query_data = {
            "query_text": "What is the main concept discussed in chapter 1?",
            "expected_document_ids": ["doc1", "doc2"],
            "top_k": 5,
            "similarity_threshold": 0.7
        }

        return await self.run_load_test(
            num_requests=100,
            concurrency=10,
            request_data=query_data
        )


def print_performance_results(result: PerformanceResult, test_name: str):
    """Print formatted performance results"""
    print(f"\n{'='*60}")
    print(f"PERFORMANCE TEST RESULTS: {test_name}")
    print(f"{'='*60}")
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
    print(f"{'='*60}\n")


async def main():
    """Main function to run performance tests"""
    parser = argparse.ArgumentParser(description="Performance test for Vector Retrieval Validation API")
    parser.add_argument("--url", default="http://localhost:8000", help="Base URL of the API")
    parser.add_argument("--quick", action="store_true", help="Run only quick tests")

    args = parser.parse_args()

    print("Starting Vector Retrieval and Pipeline Validation Performance Tests")
    print(f"Testing API at: {args.url}")
    print()

    tester = PerformanceTester(args.url)

    # Run single user test
    single_result = await tester.run_single_user_test()
    print_performance_results(single_result, "Single User")

    # Run concurrent user test
    concurrent_result = await tester.run_concurrent_test()
    print_performance_results(concurrent_result, "Concurrent Users (5 users)")

    if not args.quick:
        # Run high load test
        high_load_result = await tester.run_high_load_test()
        print_performance_results(high_load_result, "High Load (10 concurrent users)")

    # Summary evaluation
    print("PERFORMANCE EVALUATION SUMMARY:")
    print("-" * 40)

    if concurrent_result.avg_response_time < 2.0:
        print("✅ Average response time under 2s: GOOD")
    else:
        print("❌ Average response time over 2s: POOR")

    if concurrent_result.error_rate < 0.05:  # Less than 5% errors
        print("✅ Error rate under 5%: GOOD")
    else:
        print("❌ Error rate over 5%: POOR")

    if concurrent_result.p95_response_time < 5.0:  # 95% of requests under 5s
        print("✅ P95 response time under 5s: GOOD")
    else:
        print("❌ P95 response time over 5s: POOR")

    print("\nPerformance testing completed!")


if __name__ == "__main__":
    # Run the performance tests
    asyncio.run(main())