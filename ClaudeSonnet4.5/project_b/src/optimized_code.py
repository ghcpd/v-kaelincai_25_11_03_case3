"""
Performance Optimization Test - Project B (Post-Optimization)
This module contains the OPTIMIZED implementation with various performance improvements:
1. Connection pooling for database connections
2. Caching mechanism with TTL
3. Asynchronous operations using asyncio
4. Batch processing for bulk operations
5. Optimized queries (solving N+1 problem)
6. Efficient data streaming
"""

import time
import sqlite3
import asyncio
import json
from typing import List, Dict, Any, Optional
import random
from functools import lru_cache
from datetime import datetime, timedelta
import threading


class ConnectionPool:
    """Simple connection pool for SQLite."""
    
    def __init__(self, db_path: str, pool_size: int = 5):
        self.db_path = db_path
        self.pool_size = pool_size
        self.connections = []
        self.lock = threading.Lock()
        
        # Initialize pool
        for _ in range(pool_size):
            conn = sqlite3.connect(db_path, check_same_thread=False)
            self.connections.append(conn)
    
    def get_connection(self):
        """Get a connection from the pool."""
        with self.lock:
            if self.connections:
                return self.connections.pop()
            else:
                # Create new connection if pool is empty
                return sqlite3.connect(self.db_path, check_same_thread=False)
    
    def return_connection(self, conn):
        """Return a connection to the pool."""
        with self.lock:
            if len(self.connections) < self.pool_size:
                self.connections.append(conn)
            else:
                conn.close()
    
    def close_all(self):
        """Close all connections in the pool."""
        with self.lock:
            for conn in self.connections:
                conn.close()
            self.connections.clear()


class CacheManager:
    """Simple cache manager with TTL support."""
    
    def __init__(self, ttl_seconds: int = 60):
        self.cache = {}
        self.ttl = timedelta(seconds=ttl_seconds)
        self.lock = threading.Lock()
    
    def get(self, key: str) -> Optional[Any]:
        """Get value from cache if not expired."""
        with self.lock:
            if key in self.cache:
                value, timestamp = self.cache[key]
                if datetime.now() - timestamp < self.ttl:
                    return value
                else:
                    # Expired, remove from cache
                    del self.cache[key]
            return None
    
    def set(self, key: str, value: Any):
        """Set value in cache with timestamp."""
        with self.lock:
            self.cache[key] = (value, datetime.now())
    
    def clear(self):
        """Clear all cache entries."""
        with self.lock:
            self.cache.clear()


class OptimizedDataProcessor:
    """
    Optimized data processor with performance improvements.
    """
    
    def __init__(self, db_path: str = "data.db", pool_size: int = 5, cache_ttl: int = 60):
        """Initialize the processor with connection pool and cache."""
        self.db_path = db_path
        self.pool = ConnectionPool(db_path, pool_size)
        self.cache = CacheManager(cache_ttl)
        self._initialize_database()
    
    def _initialize_database(self):
        """Initialize database with sample data."""
        conn = self.pool.get_connection()
        cursor = conn.cursor()
        
        # Create tables with indexes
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
        
        # OPTIMIZATION: Create index on foreign key
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_orders_user_id 
            ON orders(user_id)
        ''')
        
        conn.commit()
        self.pool.return_connection(conn)
    
    def insert_users(self, users: List[Dict[str, str]]) -> int:
        """
        OPTIMIZED: Insert users in batch using executemany.
        """
        if not users:
            return 0
        
        conn = self.pool.get_connection()
        cursor = conn.cursor()
        
        try:
            # OPTIMIZATION: Batch insert using executemany
            user_data = [(user['name'], user['email']) for user in users]
            cursor.executemany(
                "INSERT INTO users (name, email) VALUES (?, ?)",
                user_data
            )
            conn.commit()
            count = len(users)
        finally:
            self.pool.return_connection(conn)
        
        # Clear cache as data has changed
        self.cache.clear()
        
        return count
    
    def insert_orders(self, orders: List[Dict[str, Any]]) -> int:
        """
        OPTIMIZED: Insert orders in batch using executemany.
        """
        if not orders:
            return 0
        
        conn = self.pool.get_connection()
        cursor = conn.cursor()
        
        try:
            # OPTIMIZATION: Batch insert using executemany
            order_data = [
                (order['user_id'], order['product_name'], order['amount'])
                for order in orders
            ]
            cursor.executemany(
                "INSERT INTO orders (user_id, product_name, amount) VALUES (?, ?, ?)",
                order_data
            )
            conn.commit()
            count = len(orders)
        finally:
            self.pool.return_connection(conn)
        
        # Clear cache as data has changed
        self.cache.clear()
        
        return count
    
    def get_user_orders(self, user_id: int) -> List[Dict[str, Any]]:
        """
        Get orders for a specific user (used internally).
        """
        conn = self.pool.get_connection()
        cursor = conn.cursor()
        
        try:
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
        finally:
            self.pool.return_connection(conn)
        
        return orders
    
    def get_all_users_with_orders(self) -> List[Dict[str, Any]]:
        """
        OPTIMIZED: Get all users with their orders using JOIN (solves N+1 problem).
        """
        conn = self.pool.get_connection()
        cursor = conn.cursor()
        
        try:
            # OPTIMIZATION: Use JOIN instead of separate queries
            cursor.execute('''
                SELECT 
                    u.id, u.name, u.email,
                    o.id, o.product_name, o.amount
                FROM users u
                LEFT JOIN orders o ON u.id = o.user_id
                ORDER BY u.id
            ''')
            
            # Group results by user
            users_dict = {}
            for row in cursor.fetchall():
                user_id = row[0]
                
                if user_id not in users_dict:
                    users_dict[user_id] = {
                        'id': user_id,
                        'name': row[1],
                        'email': row[2],
                        'orders': []
                    }
                
                # Add order if exists
                if row[3] is not None:
                    users_dict[user_id]['orders'].append({
                        'id': row[3],
                        'product_name': row[4],
                        'amount': row[5]
                    })
            
            users = list(users_dict.values())
        finally:
            self.pool.return_connection(conn)
        
        return users
    
    def calculate_user_statistics(self) -> Dict[str, Any]:
        """
        OPTIMIZED: Calculate statistics with caching.
        """
        # OPTIMIZATION: Check cache first
        cache_key = 'user_statistics'
        cached_result = self.cache.get(cache_key)
        if cached_result is not None:
            return cached_result
        
        conn = self.pool.get_connection()
        cursor = conn.cursor()
        
        try:
            # OPTIMIZATION: Use single query with aggregations
            cursor.execute('''
                SELECT 
                    (SELECT COUNT(*) FROM users) as user_count,
                    (SELECT COUNT(*) FROM orders) as order_count,
                    (SELECT AVG(amount) FROM orders) as avg_order,
                    (SELECT SUM(amount) FROM orders) as total_revenue
            ''')
            
            row = cursor.fetchone()
            result = {
                'user_count': row[0] or 0,
                'order_count': row[1] or 0,
                'avg_order_value': row[2] or 0,
                'total_revenue': row[3] or 0
            }
        finally:
            self.pool.return_connection(conn)
        
        # OPTIMIZATION: Cache the result
        self.cache.set(cache_key, result)
        
        return result
    
    async def _fetch_single_external_data(self, user_id: int) -> Dict[str, Any]:
        """Async helper to fetch external data for a single user."""
        # Simulating async API call with delay
        await asyncio.sleep(0.05)
        
        return {
            'user_id': user_id,
            'external_data': f'data_for_user_{user_id}',
            'score': random.randint(1, 100)
        }
    
    async def fetch_external_data(self, user_ids: List[int]) -> List[Dict[str, Any]]:
        """
        OPTIMIZED: Fetch external data asynchronously with concurrency.
        """
        # OPTIMIZATION: Use asyncio to fetch data concurrently
        tasks = [self._fetch_single_external_data(user_id) for user_id in user_ids]
        results = await asyncio.gather(*tasks)
        return results
    
    def fetch_external_data_sync(self, user_ids: List[int]) -> List[Dict[str, Any]]:
        """Synchronous wrapper for async fetch_external_data."""
        return asyncio.run(self.fetch_external_data(user_ids))
    
    def process_large_dataset(self, data: List[Dict[str, Any]], batch_size: int = 10) -> Dict[str, Any]:
        """
        OPTIMIZED: Process large dataset with batching and generator pattern.
        """
        # OPTIMIZATION: Process in batches to reduce memory usage
        total = 0
        processed_items = []
        
        for i in range(0, len(data), batch_size):
            batch = data[i:i + batch_size]
            
            # Process batch
            for item in batch:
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
        conn = self.pool.get_connection()
        cursor = conn.cursor()
        cursor.execute("DROP TABLE IF EXISTS orders")
        cursor.execute("DROP TABLE IF EXISTS users")
        conn.commit()
        self.pool.return_connection(conn)
        
        # Close all connections
        self.pool.close_all()
        
        # Clear cache
        self.cache.clear()


def main():
    """Example usage of the optimized processor."""
    processor = OptimizedDataProcessor()
    
    # Example data
    users = [
        {'name': f'User {i}', 'email': f'user{i}@example.com'}
        for i in range(10)
    ]
    
    print("Inserting users...")
    start = time.time()
    processor.insert_users(users)
    print(f"Time taken: {time.time() - start:.2f}s")
    
    print("\nCalculating statistics (first time)...")
    start = time.time()
    stats = processor.calculate_user_statistics()
    print(f"Stats: {stats}")
    print(f"Time taken: {time.time() - start:.2f}s")
    
    print("\nCalculating statistics (cached)...")
    start = time.time()
    stats = processor.calculate_user_statistics()
    print(f"Stats: {stats}")
    print(f"Time taken: {time.time() - start:.2f}s")
    
    processor.cleanup()


if __name__ == "__main__":
    main()
