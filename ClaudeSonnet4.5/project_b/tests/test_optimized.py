"""
Test suite for Project B (Post-Optimization)
Tests the optimized implementation with performance measurements.
"""

import sys
import os
import time
import json
import unittest
from typing import Dict, Any, List

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from optimized_code import OptimizedDataProcessor


class TestOptimizedPerformance(unittest.TestCase):
    """Test cases for optimized implementation."""
    
    @classmethod
    def setUpClass(cls):
        """Set up test fixtures."""
        cls.test_data_path = os.path.join(
            os.path.dirname(__file__), '..', 'data', 'test_data.json'
        )
        
        # Load test data
        with open(cls.test_data_path, 'r') as f:
            cls.test_data = json.load(f)
        
        cls.performance_metrics = []
        cls.db_path = os.path.join(
            os.path.dirname(__file__), '..', 'data', 'test.db'
        )
    
    def setUp(self):
        """Set up for each test."""
        self.processor = OptimizedDataProcessor(self.db_path, pool_size=5, cache_ttl=60)
        self.processor.cleanup()
        self.processor._initialize_database()
    
    def tearDown(self):
        """Clean up after each test."""
        self.processor.cleanup()
    
    def _measure_performance(self, test_name: str, func, *args, **kwargs):
        """Helper to measure performance."""
        start_time = time.time()
        result = func(*args, **kwargs)
        elapsed_time = time.time() - start_time
        
        metric = {
            'test_name': test_name,
            'elapsed_time': elapsed_time,
            'timestamp': time.strftime('%Y-%m-%d %H:%M:%S')
        }
        self.performance_metrics.append(metric)
        
        print(f"\n[{test_name}] Time: {elapsed_time:.4f}s")
        return result, elapsed_time
    
    def test_01_insert_small_batch(self):
        """Test Case 1: Insert small batch of users (Normal case) - OPTIMIZED."""
        print("\n" + "="*60)
        print("TEST CASE 1: Insert Small Batch (Normal) - OPTIMIZED")
        print("="*60)
        
        test_case = self.test_data['test_cases'][0]
        users = test_case['input']['users']
        
        result, elapsed = self._measure_performance(
            'insert_small_batch_optimized',
            self.processor.insert_users,
            users
        )
        
        self.assertEqual(result, test_case['expected_output']['users_inserted'])
        self.assertLess(elapsed, 1.0, "Small batch should be very fast")
        
        print(f"✓ Inserted {result} users")
        print(f"Expected: {test_case['expected_output']['users_inserted']}")
        print(f"Performance: Batch insert optimization applied")
    
    def test_02_insert_large_batch(self):
        """Test Case 2: Insert large batch of users (Stress test) - OPTIMIZED."""
        print("\n" + "="*60)
        print("TEST CASE 2: Insert Large Batch (Stress Test) - OPTIMIZED")
        print("="*60)
        
        test_case = self.test_data['test_cases'][1]
        users = test_case['input']['users']
        
        result, elapsed = self._measure_performance(
            'insert_large_batch_optimized',
            self.processor.insert_users,
            users
        )
        
        self.assertEqual(result, test_case['expected_output']['users_inserted'])
        self.assertLess(elapsed, 2.0, "Large batch should be fast with optimization")
        
        print(f"✓ Inserted {result} users in {elapsed:.2f}s")
        print(f"Performance: Batch insert significantly faster")
    
    def test_03_optimized_join_query(self):
        """Test Case 3: Optimized JOIN query (Solves N+1 problem)."""
        print("\n" + "="*60)
        print("TEST CASE 3: Optimized JOIN Query")
        print("="*60)
        
        test_case = self.test_data['test_cases'][2]
        
        # Insert users and orders
        self.processor.insert_users(test_case['input']['users'])
        self.processor.insert_orders(test_case['input']['orders'])
        
        result, elapsed = self._measure_performance(
            'optimized_join_query',
            self.processor.get_all_users_with_orders
        )
        
        self.assertEqual(len(result), test_case['expected_output']['user_count'])
        self.assertLess(elapsed, 0.5, "JOIN query should be fast")
        
        print(f"✓ Retrieved {len(result)} users with orders")
        print(f"Performance: Single JOIN query instead of N+1 queries")
    
    def test_04_statistics_with_cache(self):
        """Test Case 4: Calculate statistics with caching - OPTIMIZED."""
        print("\n" + "="*60)
        print("TEST CASE 4: Statistics With Caching - OPTIMIZED")
        print("="*60)
        
        test_case = self.test_data['test_cases'][3]
        
        # Insert data
        self.processor.insert_users(test_case['input']['users'])
        self.processor.insert_orders(test_case['input']['orders'])
        
        # Calculate multiple times to show caching benefit
        times = []
        for i in range(3):
            result, elapsed = self._measure_performance(
                f'statistics_with_cache_run_{i+1}',
                self.processor.calculate_user_statistics
            )
            times.append(elapsed)
        
        self.assertEqual(result['user_count'], test_case['expected_output']['user_count'])
        self.assertEqual(result['order_count'], test_case['expected_output']['order_count'])
        
        # Second and third calls should be much faster (cached)
        self.assertLess(times[1], times[0] * 0.5, "Cached calls should be faster")
        
        print(f"✓ Statistics calculated correctly")
        print(f"Run times: {[f'{t:.4f}s' for t in times]}")
        print(f"Performance: Caching working - subsequent calls much faster")
    
    def test_05_async_external_calls(self):
        """Test Case 5: Asynchronous external API calls - OPTIMIZED."""
        print("\n" + "="*60)
        print("TEST CASE 5: Asynchronous External Calls - OPTIMIZED")
        print("="*60)
        
        test_case = self.test_data['test_cases'][4]
        user_ids = test_case['input']['user_ids']
        
        result, elapsed = self._measure_performance(
            'async_external_calls',
            self.processor.fetch_external_data_sync,
            user_ids
        )
        
        self.assertEqual(len(result), len(user_ids))
        # With async, should be close to single call time (0.05s) instead of sum
        self.assertLess(elapsed, 0.2, "Async calls should be much faster")
        
        print(f"✓ Fetched data for {len(result)} users")
        print(f"Performance: Async calls run concurrently")
    
    def test_06_large_dataset_batching(self):
        """Test Case 6: Process large dataset with batching - OPTIMIZED."""
        print("\n" + "="*60)
        print("TEST CASE 6: Large Dataset Processing - OPTIMIZED")
        print("="*60)
        
        test_case = self.test_data['test_cases'][5]
        data = test_case['input']['data']
        
        result, elapsed = self._measure_performance(
            'large_dataset_batching',
            self.processor.process_large_dataset,
            data,
            batch_size=20
        )
        
        self.assertEqual(result['count'], test_case['expected_output']['count'])
        self.assertLess(elapsed, 1.0, "Batched processing should be fast")
        
        print(f"✓ Processed {result['count']} items")
        print(f"Performance: Batch processing optimization applied")
    
    def test_07_edge_case_empty_data(self):
        """Test Case 7: Edge case with empty data - OPTIMIZED."""
        print("\n" + "="*60)
        print("TEST CASE 7: Edge Case - Empty Data - OPTIMIZED")
        print("="*60)
        
        result, elapsed = self._measure_performance(
            'empty_data_optimized',
            self.processor.insert_users,
            []
        )
        
        self.assertEqual(result, 0)
        print(f"✓ Handled empty data correctly")
    
    def test_08_connection_pool_efficiency(self):
        """Test Case 8: Connection pool efficiency."""
        print("\n" + "="*60)
        print("TEST CASE 8: Connection Pool Efficiency")
        print("="*60)
        
        # Multiple operations to test connection reuse
        test_case = self.test_data['test_cases'][0]
        users = test_case['input']['users']
        
        start = time.time()
        for _ in range(5):
            self.processor.insert_users(users[:2])
            self.processor.calculate_user_statistics()
        elapsed = time.time() - start
        
        self.performance_metrics.append({
            'test_name': 'connection_pool_efficiency',
            'elapsed_time': elapsed,
            'timestamp': time.strftime('%Y-%m-%d %H:%M:%S')
        })
        
        print(f"✓ Multiple operations completed")
        print(f"Time: {elapsed:.4f}s")
        print(f"Performance: Connection pool reduces overhead")
    
    @classmethod
    def tearDownClass(cls):
        """Save performance metrics."""
        performance_file = os.path.join(
            os.path.dirname(__file__), '..', 'performance', 'time_optimized.txt'
        )
        
        os.makedirs(os.path.dirname(performance_file), exist_ok=True)
        
        with open(performance_file, 'w') as f:
            f.write("Performance Metrics - Optimized Implementation\n")
            f.write("="*60 + "\n\n")
            
            total_time = sum(m['elapsed_time'] for m in cls.performance_metrics)
            
            for metric in cls.performance_metrics:
                f.write(f"Test: {metric['test_name']}\n")
                f.write(f"Time: {metric['elapsed_time']:.4f}s\n")
                f.write(f"Timestamp: {metric['timestamp']}\n")
                f.write("-"*60 + "\n")
            
            f.write(f"\nTotal execution time: {total_time:.4f}s\n")
            f.write(f"Average time per test: {total_time/len(cls.performance_metrics):.4f}s\n")
        
        print(f"\n\n{'='*60}")
        print("Performance metrics saved to:", performance_file)
        print(f"Total execution time: {total_time:.4f}s")
        print(f"{'='*60}\n")


if __name__ == '__main__':
    unittest.main(verbosity=2)
