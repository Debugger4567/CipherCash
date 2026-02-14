"""
JWT token generation and validation.

Handles:
- Creating access tokens with user_id and address
- Verifying tokens and extracting payload
- Token expiration (default: 24 hours)
- Secure signing with SECRET_KEY
"""

from datetime import datetime, timedelta
from typing import Optional, Dict
from jose import JWTError, jwt
import os
import logging

logger = logging.getLogger(__name__)

# Load configuration from environment
SECRET_KEY = os.getenv("SECRET_KEY", "default-secret-key-change-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_HOURS = int(os.getenv("JWT_EXPIRATION_HOURS", "24"))

# Warn if using default secret key
if SECRET_KEY == "default-secret-key-change-in-production":
    logger.warning("⚠️  Using default SECRET_KEY - CHANGE THIS IN PRODUCTION!")


def create_access_token(user_id: int, address: str, email: str) -> str:
    """
    Create JWT access token for authenticated user.
    
    Token payload includes:
    - sub: User ID (subject)
    - address: User's wallet address
    - email: User's email
    - exp: Expiration timestamp
    - iat: Issued at timestamp
    
    Args:
        user_id: User's database ID
        address: User's wallet address
        email: User's email address
    
    Returns:
        str: Encoded JWT token
    
    Example:
        >>> token = create_access_token(123, "CC_abc123...", "user@example.com")
        >>> print(token)
        "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
    """
    # Calculate expiration time
    expire = datetime.utcnow() + timedelta(hours=ACCESS_TOKEN_EXPIRE_HOURS)
    
    # Create payload
    payload = {
        "sub": str(user_id),           # Subject (user ID)
        "address": address,             # Wallet address
        "email": email,                 # Email
        "exp": expire,                  # Expiration time
        "iat": datetime.utcnow()        # Issued at time
    }
    
    # Encode token
    encoded_jwt = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
    
    logger.debug(f"✅ Created token for user {user_id}, expires in {ACCESS_TOKEN_EXPIRE_HOURS}h")
    
    return encoded_jwt


def verify_token(token: str) -> Optional[Dict]:
    """
    Verify JWT token and return payload.
    
    Checks:
    - Token signature is valid
    - Token has not expired
    - Token format is correct
    
    Args:
        token: JWT token string
    
    Returns:
        dict: Token payload if valid, None if invalid
        Payload contains: sub (user_id), address, email, exp, iat
    
    Example:
        >>> payload = verify_token(token)
        >>> if payload:
        ...     user_id = int(payload["sub"])
        ...     address = payload["address"]
    """
    try:
        # Decode and verify token
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        
        logger.debug(f"✅ Token verified for user {payload.get('sub')}")
        
        return payload
    
    except jwt.ExpiredSignatureError:
        logger.warning("⚠️  Token has expired")
        return None
    
    except JWTError as e:
        logger.warning(f"⚠️  Token validation failed: {e}")
        return None
    
    except Exception as e:
        logger.error(f"❌ Unexpected error verifying token: {e}")
        return None


def decode_token_without_verification(token: str) -> Optional[Dict]:
    """
    Decode token without verification (for debugging only).
    
    ⚠️  WARNING: Do NOT use for authentication!
    Only use for debugging or extracting expired token info.
    
    Args:
        token: JWT token string
    
    Returns:
        dict: Token payload (unverified)
    """
    try:
        payload = jwt.decode(token, options={"verify_signature": False})
        return payload
    except Exception as e:
        logger.error(f"❌ Failed to decode token: {e}")
        return None


def get_token_expiration_time(token: str) -> Optional[datetime]:
    """
    Get token expiration time without verification.
    
    Args:
        token: JWT token string
    
    Returns:
        datetime: Expiration time, or None if invalid
    """
    payload = decode_token_without_verification(token)
    
    if payload and "exp" in payload:
        return datetime.fromtimestamp(payload["exp"])
    
    return None


def is_token_expired(token: str) -> bool:
    """
    Check if token is expired without full verification.
    
    Args:
        token: JWT token string
    
    Returns:
        bool: True if expired, False if valid
    """
    exp_time = get_token_expiration_time(token)
    
    if exp_time:
        return datetime.utcnow() > exp_time
    
    return True  # If can't determine, assume expired
