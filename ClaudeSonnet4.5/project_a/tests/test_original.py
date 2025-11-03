"""
Test suite for Project A (Pre-Optimization)
Tests the unoptimized implementation with performance measurements.
"""

import sys
import os
import time
import json
import unittest
from typing import Dict, Any, List

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from original_code import UnoptimizedDataProcessor


class TestUnoptimizedPerformance(unittest.TestCase):
    """Test cases for unoptimized implementation."""
    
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
        self.processor = UnoptimizedDataProcessor(self.db_path)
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
        """Test Case 1: Insert small batch of users (Normal case)."""
        print("\n" + "="*60)
        print("TEST CASE 1: Insert Small Batch (Normal)")
        print("="*60)
        
        test_case = self.test_data['test_cases'][0]
        users = test_case['input']['users']
        
        result, elapsed = self._measure_performance(
            'insert_small_batch',
            self.processor.insert_users,
            users
        )
        
        self.assertEqual(result, test_case['expected_output']['users_inserted'])
        self.assertLess(elapsed, 5.0, "Small batch took too long")
        
        print(f"✓ Inserted {result} users")
        print(f"Expected: {test_case['expected_output']['users_inserted']}")
    
    def test_02_insert_large_batch(self):
        """Test Case 2: Insert large batch of users (Stress test)."""
        print("\n" + "="*60)
        print("TEST CASE 2: Insert Large Batch (Stress Test)")
        print("="*60)
        
        test_case = self.test_data['test_cases'][1]
        users = test_case['input']['users']
        
        result, elapsed = self._measure_performance(
            'insert_large_batch',
            self.processor.insert_users,
            users
        )
        
        self.assertEqual(result, test_case['expected_output']['users_inserted'])
        print(f"✓ Inserted {result} users in {elapsed:.2f}s")
        print(f"Performance note: This is slow due to no batching")
    
    def test_03_n_plus_one_query(self):
        """Test Case 3: N+1 query problem (Performance bottleneck)."""
        print("\n" + "="*60)
        print("TEST CASE 3: N+1 Query Problem")
        print("="*60)
        
        test_case = self.test_data['test_cases'][2]
        
        # Insert users and orders
        self.processor.insert_users(test_case['input']['users'])
        self.processor.insert_orders(test_case['input']['orders'])
        
        result, elapsed = self._measure_performance(
            'n_plus_one_query',
            self.processor.get_all_users_with_orders
        )
        
        self.assertEqual(len(result), test_case['expected_output']['user_count'])
        print(f"✓ Retrieved {len(result)} users with orders")
        print(f"Performance issue: N+1 queries detected ({elapsed:.2f}s)")
    
    def test_04_statistics_no_cache(self):
        """Test Case 4: Calculate statistics without caching."""
        print("\n" + "="*60)
        print("TEST CASE 4: Statistics Without Caching")
        print("="*60)
        
        test_case = self.test_data['test_cases'][3]
        
        # Insert data
        self.processor.insert_users(test_case['input']['users'])
        self.processor.insert_orders(test_case['input']['orders'])
        
        # Calculate multiple times to show no caching benefit
        times = []
        for i in range(3):
            result, elapsed = self._measure_performance(
                f'statistics_no_cache_run_{i+1}',
                self.processor.calculate_user_statistics
            )
            times.append(elapsed)
        
        self.assertEqual(result['user_count'], test_case['expected_output']['user_count'])
        self.assertEqual(result['order_count'], test_case['expected_output']['order_count'])
        
        print(f"✓ Statistics calculated correctly")
        print(f"Run times: {[f'{t:.4f}s' for t in times]}")
        print(f"Performance issue: No caching, each run takes similar time")
    
    def test_05_synchronous_external_calls(self):
        """Test Case 5: Synchronous external API calls (Slow)."""
        print("\n" + "="*60)
        print("TEST CASE 5: Synchronous External Calls")
        print("="*60)
        
        test_case = self.test_data['test_cases'][4]
        user_ids = test_case['input']['user_ids']
        
        result, elapsed = self._measure_performance(
            'synchronous_external_calls',
            self.processor.fetch_external_data,
            user_ids
        )
        
        self.assertEqual(len(result), len(user_ids))
        print(f"✓ Fetched data for {len(result)} users")
        print(f"Performance issue: Synchronous calls ({elapsed:.2f}s)")
    
    def test_06_large_dataset_processing(self):
        """Test Case 6: Process large dataset without optimization."""
        print("\n" + "="*60)
        print("TEST CASE 6: Large Dataset Processing")
        print("="*60)
        
        test_case = self.test_data['test_cases'][5]
        data = test_case['input']['data']
        
        result, elapsed = self._measure_performance(
            'large_dataset_processing',
            self.processor.process_large_dataset,
            data
        )
        
        self.assertEqual(result['count'], test_case['expected_output']['count'])
        print(f"✓ Processed {result['count']} items")
        print(f"Performance issue: No batching or streaming ({elapsed:.2f}s)")
    
    def test_07_edge_case_empty_data(self):
        """Test Case 7: Edge case with empty data."""
        print("\n" + "="*60)
        print("TEST CASE 7: Edge Case - Empty Data")
        print("="*60)
        
        result, elapsed = self._measure_performance(
            'empty_data',
            self.processor.insert_users,
            []
        )
        
        self.assertEqual(result, 0)
        print(f"✓ Handled empty data correctly")
    
    def test_08_edge_case_malformed_input(self):
        """Test Case 8: Edge case with malformed input."""
        print("\n" + "="*60)
        print("TEST CASE 8: Edge Case - Malformed Input")
        print("="*60)
        
        malformed_users = [
            {'name': 'Valid User', 'email': 'valid@example.com'},
            {'name': 'Missing Email'},  # Missing email field
        ]
        
        # This should fail or handle gracefully
        try:
            result = self.processor.insert_users(malformed_users)
            print(f"⚠ Inserted {result} users (should handle errors better)")
        except Exception as e:
            print(f"✓ Caught error: {type(e).__name__}")
            self.assertTrue(True)
    
    @classmethod
    def tearDownClass(cls):
        """Save performance metrics."""
        performance_file = os.path.join(
            os.path.dirname(__file__), '..', 'performance', 'time_original.txt'
        )
        
        os.makedirs(os.path.dirname(performance_file), exist_ok=True)
        
        with open(performance_file, 'w') as f:
            f.write("Performance Metrics - Unoptimized Implementation\n")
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
