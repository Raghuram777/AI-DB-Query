"""
Database Connector - Handles PostgreSQL connections and queries
"""

import psycopg2
from psycopg2 import pool, sql
from psycopg2.extras import RealDictCursor
from typing import List, Dict, Any, Optional, Tuple
from contextlib import contextmanager
import yaml
from src.utils.logger import get_logger

logger = get_logger(__name__)


class DatabaseConnector:
    """
    Manages PostgreSQL database connections with connection pooling.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize database connector.
        
        Args:
            config: Database configuration dictionary. If None, loads from config.yaml
        """
        self.config = config or self._load_config()
        self.connection_pool = None
        self._initialize_pool()
    
    def _load_config(self) -> Dict[str, Any]:
        """Load database configuration from config.yaml"""
        try:
            with open('config.yaml', 'r') as f:
                config = yaml.safe_load(f)
            return config.get('database', {})
        except Exception as e:
            logger.error(f"Failed to load database config: {e}")
            return {
                'host': 'localhost',
                'port': 5432,
                'database': 'testdb',
                'user': 'postgres',
                'password': '',
                'pool_size': 5,
                'max_overflow': 10
            }
    
    def _initialize_pool(self):
        """Initialize connection pool"""
        try:
            pool_size = self.config.get('pool_size', 5)
            max_overflow = self.config.get('max_overflow', 10)
            
            self.connection_pool = psycopg2.pool.ThreadedConnectionPool(
                minconn=1,
                maxconn=pool_size + max_overflow,
                host=self.config.get('host', 'localhost'),
                port=self.config.get('port', 5432),
                database=self.config.get('database', 'testdb'),
                user=self.config.get('user', 'postgres'),
                password=self.config.get('password', '')
            )
            logger.info("Database connection pool initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize connection pool: {e}")
            self.connection_pool = None
    
    def update_config(self, host: str, port: int, database: str, user: str, password: str):
        """
        Update database configuration and reinitialize pool.
        
        Args:
            host: Database host
            port: Database port
            database: Database name
            user: Database user
            password: Database password
        """
        # Close existing pool
        if self.connection_pool:
            self.connection_pool.closeall()
        
        # Update config
        self.config = {
            'host': host,
            'port': port,
            'database': database,
            'user': user,
            'password': password,
            'pool_size': self.config.get('pool_size', 5),
            'max_overflow': self.config.get('max_overflow', 10)
        }
        
        # Reinitialize pool
        self._initialize_pool()
        logger.info(f"Database config updated: {host}:{port}/{database}")
    
    @contextmanager
    def get_connection(self):
        """
        Get a connection from the pool (context manager).
        
        Yields:
            Database connection
        """
        connection = None
        try:
            if not self.connection_pool:
                raise Exception("Connection pool not initialized")
            
            connection = self.connection_pool.getconn()
            yield connection
        except Exception as e:
            logger.error(f"Error getting connection: {e}")
            raise
        finally:
            if connection:
                self.connection_pool.putconn(connection)
    
    def test_connection(self) -> Tuple[bool, Optional[str]]:
        """
        Test database connection.
        
        Returns:
            Tuple of (success, error_message)
        """
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute("SELECT 1")
                    cursor.fetchone()
            logger.info("Database connection test successful")
            return True, None
        except Exception as e:
            error_msg = str(e)
            logger.error(f"Database connection test failed: {error_msg}")
            return False, error_msg
    
    def execute_query(self, query: str, params: Optional[Tuple] = None) -> List[Dict[str, Any]]:
        """
        Execute a SELECT query and return results.
        
        Args:
            query: SQL query string
            params: Query parameters (for parameterized queries)
            
        Returns:
            List of dictionaries representing rows
        """
        try:
            with self.get_connection() as conn:
                with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                    cursor.execute(query, params)
                    results = cursor.fetchall()
                    return [dict(row) for row in results]
        except Exception as e:
            logger.error(f"Query execution failed: {e}")
            raise
    
    def execute_explain(self, query: str, analyze: bool = False) -> Dict[str, Any]:
        """
        Execute EXPLAIN or EXPLAIN ANALYZE on a query.
        
        Args:
            query: SQL query string
            analyze: If True, use EXPLAIN ANALYZE (actually executes query)
            
        Returns:
            Execution plan as dictionary
        """
        try:
            explain_cmd = "EXPLAIN (FORMAT JSON, ANALYZE TRUE, BUFFERS TRUE)" if analyze else "EXPLAIN (FORMAT JSON)"
            full_query = f"{explain_cmd} {query}"
            
            with self.get_connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute(full_query)
                    result = cursor.fetchone()
                    
                    if result and len(result) > 0:
                        plan = result[0]
                        # PostgreSQL returns a list with one element
                        if isinstance(plan, list) and len(plan) > 0:
                            return plan[0]
                        return plan
                    
                    return {}
        except Exception as e:
            logger.error(f"EXPLAIN execution failed: {e}")
            raise
    
    def get_table_info(self, table_name: str) -> List[Dict[str, Any]]:
        """
        Get column information for a table.
        
        Args:
            table_name: Name of the table
            
        Returns:
            List of dictionaries with column information
        """
        query = """
            SELECT 
                column_name,
                data_type,
                character_maximum_length,
                is_nullable,
                column_default
            FROM information_schema.columns
            WHERE table_name = %s
            ORDER BY ordinal_position
        """
        
        try:
            return self.execute_query(query, (table_name,))
        except Exception as e:
            logger.error(f"Failed to get table info for {table_name}: {e}")
            return []
    
    def get_table_stats(self, table_name: str) -> Optional[Dict[str, Any]]:
        """
        Get statistics for a table.
        
        Args:
            table_name: Name of the table
            
        Returns:
            Dictionary with table statistics
        """
        query = """
            SELECT 
                schemaname,
                tablename,
                n_live_tup as row_count,
                n_dead_tup as dead_rows,
                last_vacuum,
                last_autovacuum,
                last_analyze,
                last_autoanalyze
            FROM pg_stat_user_tables
            WHERE tablename = %s
        """
        
        try:
            results = self.execute_query(query, (table_name,))
            return results[0] if results else None
        except Exception as e:
            logger.error(f"Failed to get table stats for {table_name}: {e}")
            return None
    
    def get_indexes(self, table_name: str) -> List[Dict[str, Any]]:
        """
        Get indexes for a table.
        
        Args:
            table_name: Name of the table
            
        Returns:
            List of dictionaries with index information
        """
        query = """
            SELECT
                indexname as index_name,
                indexdef as index_definition
            FROM pg_indexes
            WHERE tablename = %s
        """
        
        try:
            return self.execute_query(query, (table_name,))
        except Exception as e:
            logger.error(f"Failed to get indexes for {table_name}: {e}")
            return []
    
    def close(self):
        """Close all connections in the pool"""
        if self.connection_pool:
            self.connection_pool.closeall()
            logger.info("Database connection pool closed")
