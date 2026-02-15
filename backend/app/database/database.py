"""
database.py - Database connection and query execution for CipherCash

Provides:
- Connection pooling (reuse connections)
- Error handling (exceptions caught and logged)
- Query execution (SELECT, INSERT, UPDATE, DELETE)
- Transaction management (commit/rollback)
- Logging (debug failures)

Uses: PostgreSQL via psycopg2
"""

import os
import logging
from contextlib import contextmanager
import psycopg2
from psycopg2 import pool, Error as PgError
from psycopg2.extras import RealDictCursor
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Database configuration
DATABASE_URL = os.getenv("DATABASE_URL")
print("DATABASE_URL loaded:", DATABASE_URL)
logger.info(f"DATABASE_URL loaded: {DATABASE_URL}")

if not DATABASE_URL:
    logger.error("DATABASE_URL environment variable not set")
    raise RuntimeError("DATABASE_URL not configured")

# Connection pool (reuse connections, much faster)
try:
    connection_pool = pool.SimpleConnectionPool(
        minconn=1,
        maxconn=10,
        dsn=DATABASE_URL
    )
    logger.info("✅ Database connection pool initialized")
except PgError as e:
    logger.error(f"❌ Failed to create connection pool: {e}")
    raise


@contextmanager
def get_connection():
    """
    Context manager for database connections.
    
    Automatically closes connection and handles errors.
    
    Usage:
        with get_connection() as conn:
            cur = conn.cursor()
            cur.execute("SELECT * FROM users")
    
    Yields:
        psycopg2.connection: Database connection from pool
    
    Raises:
        RuntimeError: If connection pool exhausted
        psycopg2.Error: If database error occurs
    """
    conn = None
    try:
        conn = connection_pool.getconn()
        logger.debug("📌 Got connection from pool")
        yield conn
    except Exception as e:
        logger.error(f"❌ Connection error: {e}")
        if conn:
            conn.rollback()  # Rollback on error
        raise
    finally:
        if conn:
            connection_pool.putconn(conn)
            logger.debug("📌 Returned connection to pool")


def execute_query(query, params=None, fetch=False):
    """
    Execute a database query safely with error handling.
    
    Args:
        query: SQL query string
        params: Query parameters (prevents SQL injection)
        fetch: If True, return results; if False, return None
    
    Returns:
        list: Query results if fetch=True, None otherwise
    
    Raises:
        ValueError: If query or DATABASE_URL invalid
        psycopg2.Error: If database error occurs
    
    Examples:
        # SELECT
        results = execute_query(
            "SELECT * FROM users WHERE id = %s",
            params=(1,),
            fetch=True
        )
        
        # INSERT
        execute_query(
            "INSERT INTO users (name, email) VALUES (%s, %s)",
            params=("Matt", "matt@example.com")
        )
        
        # DELETE
        execute_query(
            "DELETE FROM users WHERE id = %s",
            params=(1,)
        )
    """
    # Validate inputs
    if not query:
        raise ValueError("Query cannot be empty")
    
    query = query.strip()
    
    try:
        with get_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                # Execute query with parameters (prevents SQL injection)
                cur.execute(query, params)
                
                # Fetch results if requested
                if fetch:
                    result = cur.fetchall()
                    logger.debug(f"✅ Query returned {len(result)} rows")
                    return result
                else:
                    # For INSERT/UPDATE/DELETE, return number of affected rows
                    affected = cur.rowcount
                    logger.info(f"✅ Query affected {affected} rows")
                    conn.commit()
                    return affected
    
    except PgError as e:
        logger.error(f"❌ Database error: {e}")
        raise
    except Exception as e:
        logger.error(f"❌ Unexpected error: {e}")
        raise


def execute_query_dict(query, params=None):
    """
    Execute SELECT query and return results as dictionaries.
    
    Args:
        query: SQL SELECT query
        params: Query parameters
    
    Returns:
        list: List of dictionaries (one per row)
    
    Example:
        results = execute_query_dict(
            "SELECT id, name, balance FROM wallets WHERE user_id = %s",
            params=(user_id,)
        )
        for row in results:
            print(row['name'], row['balance'])
    """
    return execute_query(query, params, fetch=True)


def execute_query_scalar(query, params=None):
    """
    Execute query and return single value (first column of first row).
    
    Args:
        query: SQL query
        params: Query parameters
    
    Returns:
        Single value or None
    
    Example:
        count = execute_query_scalar(
            "SELECT COUNT(*) as count FROM transactions"
        )
        print(f"Total transactions: {count['count']}")
    """
    results = execute_query(query, params, fetch=True)
    return results[0] if results else None


def execute_transaction(queries):
    """
    Execute multiple queries in a single transaction.
    
    All queries succeed together or all fail together (ACID).
    
    Args:
        queries: List of (query, params) tuples
    
    Returns:
        bool: True if all succeeded, False otherwise
    
    Example:
        success = execute_transaction([
            ("INSERT INTO blocks (hash, index) VALUES (%s, %s)", (hash1, 0)),
            ("INSERT INTO transactions (block_id, from_addr) VALUES (%s, %s)", (block_id, addr)),
        ])
    """
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                for query, params in queries:
                    cur.execute(query, params)
                conn.commit()
                logger.info(f"✅ Transaction: {len(queries)} queries executed")
                return True
    except PgError as e:
        logger.error(f"❌ Transaction failed: {e}")
        return False
    except Exception as e:
        logger.error(f"❌ Unexpected transaction error: {e}")
        return False


def close_pool():
    """
    Close all connections in the pool.
    
    Call on application shutdown.
    """
    try:
        connection_pool.closeall()
        logger.info("✅ Connection pool closed")
    except Exception as e:
        logger.error(f"❌ Error closing pool: {e}")


def check_database():
    """
    Test database connection and return status.
    
    Returns:
        tuple: (is_connected: bool, message: str)
    
    Usage:
        is_connected, msg = check_database()
        if is_connected:
            print("✅ Database online")
        else:
            print(f"❌ {msg}")
    """
    try:
        result = execute_query("SELECT 1", fetch=True)
        return True, "✅ Database connection successful"
    except Exception as e:
        return False, f"❌ Database connection failed: {str(e)}"
 
 