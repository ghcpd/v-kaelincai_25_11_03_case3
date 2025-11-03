"""
Performance Optimization Test - Project A (Pre-Optimization)
This module contains the UNOPTIMIZED implementation with various performance bottlenecks:
1. No connection pooling for database connections
2. No caching mechanism
3. Synchronous API calls
4. Inefficient data processing (no batching)
5. N+1 query problem
"""

import time
import sqlite3
import requests
import json
from typing import List, Dict, Any
import random


class UnoptimizedDataProcessor:
    """
    Unoptimized data processor with multiple performance issues.
    """
    
    def __init__(self, db_path: str = "data.db"):
        """Initialize the processor with database path."""
        self.db_path = db_path
        self._initialize_database()
    
    def _initialize_database(self):
        """Initialize database with sample data."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create tables
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY,
                user_id INTEGER,
                product_name TEXT NOT NULL,
                amount REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def insert_users(self, users: List[Dict[str, str]]) -> int:
        """
        Insert users one by one (INEFFICIENT - No batching).
        """
        count = 0
        for user in users:
            # BOTTLENECK: Creating new connection for each insert
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute(
                "INSERT INTO users (name, email) VALUES (?, ?)",
                (user['name'], user['email'])
            )
            conn.commit()
            conn.close()
            count += 1
            
            # BOTTLENECK: Simulating slow processing
            time.sleep(0.01)
        
        return count
    
    def insert_orders(self, orders: List[Dict[str, Any]]) -> int:
        """
        Insert orders one by one (INEFFICIENT - No batching).
        """
        count = 0
        for order in orders:
            # BOTTLENECK: Creating new connection for each insert
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute(
                "INSERT INTO orders (user_id, product_name, amount) VALUES (?, ?, ?)",
                (order['user_id'], order['product_name'], order['amount'])
            )
            conn.commit()
            conn.close()
            count += 1
            
            # BOTTLENECK: Simulating slow processing
            time.sleep(0.01)
        
        return count
    
    def get_user_orders(self, user_id: int) -> List[Dict[str, Any]]:
        """
        Get orders for a specific user.
        """
        # BOTTLENECK: New connection every time
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute(
            "SELECT id, product_name, amount FROM orders WHERE user_id = ?",
            (user_id,)
        )
        
        orders = []
        for row in cursor.fetchall():
            orders.append({
                'id': row[0],
                'product_name': row[1],
                'amount': row[2]
            })
        
        conn.close()
        return orders
    
    def get_all_users_with_orders(self) -> List[Dict[str, Any]]:
        """
        Get all users with their orders (N+1 QUERY PROBLEM).
        """
        # BOTTLENECK: New connection
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("SELECT id, name, email FROM users")
        users = []
        
        for row in cursor.fetchall():
            user = {
                'id': row[0],
                'name': row[1],
                'email': row[2],
                'orders': []
            }
            
            # BOTTLENECK: N+1 query problem - one query per user
            user['orders'] = self.get_user_orders(row[0])
            users.append(user)
        
        conn.close()
        return users
    
    def calculate_user_statistics(self) -> Dict[str, Any]:
        """
        Calculate statistics without any caching.
        """
        # BOTTLENECK: No caching, recalculates every time
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Multiple separate queries instead of one optimized query
        cursor.execute("SELECT COUNT(*) FROM users")
        user_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM orders")
        order_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT AVG(amount) FROM orders")
        avg_order = cursor.fetchone()[0] or 0
        
        cursor.execute("SELECT SUM(amount) FROM orders")
        total_revenue = cursor.fetchone()[0] or 0
        
        conn.close()
        
        # BOTTLENECK: Simulating complex calculation
        time.sleep(0.1)
        
        return {
            'user_count': user_count,
            'order_count': order_count,
            'avg_order_value': avg_order,
            'total_revenue': total_revenue
        }
    
    def fetch_external_data(self, user_ids: List[int]) -> List[Dict[str, Any]]:
        """
        Fetch external data synchronously (SLOW).
        """
        results = []
        
        for user_id in user_ids:
            # BOTTLENECK: Synchronous API calls, no concurrency
            # Simulating API call with delay
            time.sleep(0.05)
            
            # Simulated external data
            results.append({
                'user_id': user_id,
                'external_data': f'data_for_user_{user_id}',
                'score': random.randint(1, 100)
            })
        
        return results
    
    def process_large_dataset(self, data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Process large dataset inefficiently without streaming or batching.
        """
        # BOTTLENECK: Loading all data into memory at once
        # BOTTLENECK: Inefficient iteration without optimization
        
        total = 0
        processed_items = []
        
        for item in data:
            # BOTTLENECK: Complex operation for each item
            time.sleep(0.001)
            
            processed_value = item.get('value', 0) * 2
            total += processed_value
            
            processed_items.append({
                'id': item.get('id'),
                'processed_value': processed_value
            })
        
        return {
            'total': total,
            'count': len(processed_items),
            'items': processed_items
        }
    
    def cleanup(self):
        """Clean up database."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("DROP TABLE IF EXISTS orders")
        cursor.execute("DROP TABLE IF EXISTS users")
        conn.commit()
        conn.close()


def main():
    """Example usage of the unoptimized processor."""
    processor = UnoptimizedDataProcessor()
    
    # Example data
    users = [
        {'name': f'User {i}', 'email': f'user{i}@example.com'}
        for i in range(10)
    ]
    
    print("Inserting users...")
    start = time.time()
    processor.insert_users(users)
    print(f"Time taken: {time.time() - start:.2f}s")
    
    print("\nCalculating statistics...")
    start = time.time()
    stats = processor.calculate_user_statistics()
    print(f"Stats: {stats}")
    print(f"Time taken: {time.time() - start:.2f}s")
    
    processor.cleanup()


if __name__ == "__main__":
    main()
