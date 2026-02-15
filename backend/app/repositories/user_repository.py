"""
User database operations (CRUD).

Provides functions for:
- Creating users
- Finding users (by email, address, ID)
- Updating user data (login timestamps, failed attempts)
- Checking existence (email, username, address)
- Account security (lockouts, failed login tracking)
"""

import logging
from typing import Optional
from datetime import datetime, timedelta
from app.database.database import execute_query_dict, execute_query
from app.models.user import User

logger = logging.getLogger(__name__)


def create_user(user: User) -> Optional[int]:
    """
    Create new user in database.
    
    Args:
        user: User instance with all fields populated
    
    Returns:
        int: User ID if successful, None if failed
    """
    try:
        from app.database.database import get_connection
        from psycopg2.extras import RealDictCursor
        
        query = """
        INSERT INTO users (
            email, username, password_hash, address,
            public_key, encrypted_private_key, created_at, is_active,
            last_login, failed_login_attempts, locked_until, is_admin, recovery_phrase_hash
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        RETURNING id
        """

        params = (
            user.email,
            user.username,
            user.password_hash,
            user.address,
            user.public_key,
            user.encrypted_private_key,
            user.created_at,
            user.is_active,
            user.last_login,
            user.failed_login_attempts,
            user.locked_until,
            user.is_admin,
            user.recovery_phrase_hash
        )
        
        # Use direct connection to ensure proper transaction handling
        with get_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(query, params)
                result = cur.fetchone()
                conn.commit()
                
                if result:
                    user_id = result['id']
                    logger.info(f"✅ User created: {user.email} (ID: {user_id})")
                    return user_id
                
                return None
    
    except Exception as e:
        logger.error(f"❌ Failed to create user: {e}")
        import traceback
        traceback.print_exc()
        return None


def get_user_by_email(email: str) -> Optional[User]:
    """
    Get user by email address.
    
    Args:
        email: User email
    
    Returns:
        User: User instance if found, None if not found
    """
    try:
        query = "SELECT * FROM users WHERE email = %s"
        result = execute_query_dict(query, params=(email,))
        
        if result:
            return User.from_dict(result[0])
        
        return None
    
    except Exception as e:
        logger.error(f"❌ Failed to get user by email: {e}")
        return None


def get_user_by_address(address: str) -> Optional[User]:
    """
    Get user by wallet address.
    
    Args:
        address: Wallet address (CC_...)
    
    Returns:
        User: User instance if found, None if not found
    """
    try:
        query = "SELECT * FROM users WHERE address = %s"
        result = execute_query_dict(query, params=(address,))
        
        if result:
            return User.from_dict(result[0])
        
        return None
    
    except Exception as e:
        logger.error(f"❌ Failed to get user by address: {e}")
        return None


def get_user_by_id(user_id: int) -> Optional[User]:
    """
    Get user by database ID.
    
    Args:
        user_id: User database ID
    
    Returns:
        User: User instance if found, None if not found
    """
    try:
        query = "SELECT * FROM users WHERE id = %s"
        result = execute_query_dict(query, params=(user_id,))
        
        if result:
            return User.from_dict(result[0])
        
        return None
    
    except Exception as e:
        logger.error(f"❌ Failed to get user by ID: {e}")
        return None


def get_user_by_username(username: str) -> Optional[User]:
    """
    Get user by username.
    
    Args:
        username: Username
    
    Returns:
        User: User instance if found, None if not found
    """
    try:
        query = "SELECT * FROM users WHERE username = %s"
        result = execute_query_dict(query, params=(username,))
        
        if result:
            return User.from_dict(result[0])
        
        return None
    
    except Exception as e:
        logger.error(f"❌ Failed to get user by username: {e}")
        return None


def email_exists(email: str) -> bool:
    """
    Check if email is already registered.
    
    Args:
        email: Email address to check
    
    Returns:
        bool: True if email exists, False otherwise
    """
    try:
        query = "SELECT COUNT(*) as count FROM users WHERE email = %s"
        result = execute_query_dict(query, params=(email,))
        return result[0]['count'] > 0 if result else False
    
    except Exception as e:
        logger.error(f"❌ Failed to check email existence: {e}")
        return False


def username_exists(username: str) -> bool:
    """
    Check if username is already taken.
    
    Args:
        username: Username to check
    
    Returns:
        bool: True if username exists, False otherwise
    """
    try:
        query = "SELECT COUNT(*) as count FROM users WHERE username = %s"
        result = execute_query_dict(query, params=(username,))
        return result[0]['count'] > 0 if result else False
    
    except Exception as e:
        logger.error(f"❌ Failed to check username existence: {e}")
        return False


def address_exists(address: str) -> bool:
    """
    Check if wallet address is already registered.
    
    Args:
        address: Wallet address to check
    
    Returns:
        bool: True if address exists, False otherwise
    """
    try:
        query = "SELECT COUNT(*) as count FROM users WHERE address = %s"
        result = execute_query_dict(query, params=(address,))
        return result[0]['count'] > 0 if result else False
    
    except Exception as e:
        logger.error(f"❌ Failed to check address existence: {e}")
        return False


def update_last_login(user_id: int) -> bool:
    """
    Update user's last login timestamp to now.
    
    Args:
        user_id: User database ID
    
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        query = "UPDATE users SET last_login = %s WHERE id = %s"
        execute_query(query, params=(datetime.utcnow(), user_id))
        logger.debug(f"✅ Updated last login for user {user_id}")
        return True
    
    except Exception as e:
        logger.error(f"❌ Failed to update last login: {e}")
        return False


def increment_failed_login_attempts(user_id: int) -> bool:
    """
    Increment failed login attempt counter.
    
    Args:
        user_id: User database ID
    
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        query = "UPDATE users SET failed_login_attempts = failed_login_attempts + 1 WHERE id = %s"
        execute_query(query, params=(user_id,))
        logger.debug(f"⚠️  Incremented failed login attempts for user {user_id}")
        return True
    
    except Exception as e:
        logger.error(f"❌ Failed to increment failed login attempts: {e}")
        return False


def reset_failed_login_attempts(user_id: int) -> bool:
    """
    Reset failed login attempts to 0 (after successful login).
    
    Args:
        user_id: User database ID
    
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        query = "UPDATE users SET failed_login_attempts = 0, locked_until = NULL WHERE id = %s"
        execute_query(query, params=(user_id,))
        logger.debug(f"✅ Reset failed login attempts for user {user_id}")
        return True
    
    except Exception as e:
        logger.error(f"❌ Failed to reset failed login attempts: {e}")
        return False


def lock_account(user_id: int, duration_minutes: int = 15) -> bool:
    """
    Lock user account for specified duration.
    
    Args:
        user_id: User database ID
        duration_minutes: Lock duration in minutes (default: 15)
    
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        locked_until = datetime.utcnow() + timedelta(minutes=duration_minutes)
        query = "UPDATE users SET locked_until = %s WHERE id = %s"
        execute_query(query, params=(locked_until, user_id))
        logger.warning(f"🔒 Locked account for user {user_id} until {locked_until}")
        return True
    
    except Exception as e:
        logger.error(f"❌ Failed to lock account: {e}")
        return False


def get_all_users(limit: int = 100, offset: int = 0) -> list[User]:
    """
    Get all users (admin function).
    
    Args:
        limit: Maximum number of users to return
        offset: Number of users to skip
    
    Returns:
        list[User]: List of User instances
    """
    try:
        query = "SELECT * FROM users ORDER BY created_at DESC LIMIT %s OFFSET %s"
        results = execute_query_dict(query, params=(limit, offset))
        
        return [User.from_dict(row) for row in results]
    
    except Exception as e:
        logger.error(f"❌ Failed to get all users: {e}")
        return []


def get_user_count() -> int:
    """
    Get total number of registered users.
    
    Returns:
        int: Total user count
    """
    try:
        query = "SELECT COUNT(*) as count FROM users"
        result = execute_query_dict(query)
        return result[0]['count'] if result else 0
    
    except Exception as e:
        logger.error(f"❌ Failed to get user count: {e}")
        return 0
