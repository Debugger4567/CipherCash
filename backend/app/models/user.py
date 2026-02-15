"""
User model for database operations.

Represents a user account with:
- Authentication (email, password hash)
- Wallet (address, public key, encrypted private key)
- Metadata (creation time, last login)
"""

from typing import Optional
from datetime import datetime


class User:
    """
    User model (dict-based for Supabase compatibility).
    
    Fields:
    - id: User database ID
    - email: User email (unique)
    - username: Display name (unique)
    - password_hash: Bcrypt hashed password
    - address: Wallet address (CC_...)
    - public_key: ECDSA public key (PEM format)
    - encrypted_private_key: Encrypted private key (PEM format)
    - created_at: Account creation timestamp
    - is_active: Account status (active/disabled)
    - last_login: Last login timestamp
    - failed_login_attempts: Failed login counter (security)
    - locked_until: Account lockout expiry (security)
    - is_admin: Admin privileges flag
    - recovery_phrase_hash: Bcrypt hash of recovery phrase (for verification)
    """
    
    def __init__(
        self,
        id: Optional[int] = None,
        email: str = "",
        username: str = "",
        password_hash: str = "",
        address: str = "",
        public_key: str = "",
        encrypted_private_key: str = "",
        created_at: Optional[datetime] = None,
        is_active: bool = True,
        last_login: Optional[datetime] = None,
        failed_login_attempts: int = 0,
        locked_until: Optional[datetime] = None,
        is_admin: bool = False,
        recovery_phrase_hash: str = ""
    ):
        self.id = id
        self.email = email
        self.username = username
        self.password_hash = password_hash
        self.address = address
        self.public_key = public_key
        self.encrypted_private_key = encrypted_private_key
        self.created_at = created_at or datetime.utcnow()
        self.is_active = is_active
        self.last_login = last_login
        self.failed_login_attempts = failed_login_attempts
        self.locked_until = locked_until
        self.is_admin = is_admin
        self.recovery_phrase_hash = recovery_phrase_hash
    
    def to_dict(self) -> dict:
        """
        Convert User to dictionary for database operations.
        
        Returns:
            dict: All user fields as dictionary
        """
        return {
            "id": self.id,
            "email": self.email,
            "username": self.username,
            "password_hash": self.password_hash,
            "address": self.address,
            "public_key": self.public_key,
            "encrypted_private_key": self.encrypted_private_key,
            "created_at": self.created_at,
            "is_active": self.is_active,
            "last_login": self.last_login,
            "failed_login_attempts": self.failed_login_attempts,
            "locked_until": self.locked_until,
            "is_admin": self.is_admin,
            "recovery_phrase_hash": self.recovery_phrase_hash
        }
    
    @staticmethod
    def from_dict(data: dict) -> 'User':
        """
        Create User instance from database dictionary.
        
        Args:
            data: Dictionary from database query
        
        Returns:
            User: User instance
        """
        return User(
            id=data.get("id"),
            email=data.get("email"),
            username=data.get("username"),
            password_hash=data.get("password_hash"),
            address=data.get("address"),
            public_key=data.get("public_key"),
            encrypted_private_key=data.get("encrypted_private_key"),
            created_at=data.get("created_at"),
            is_active=data.get("is_active", True),
            last_login=data.get("last_login"),
            failed_login_attempts=data.get("failed_login_attempts", 0),
            locked_until=data.get("locked_until"),
            is_admin=data.get("is_admin", False),
            recovery_phrase_hash=data.get("recovery_phrase_hash", "")
        )
    
    def is_locked(self) -> bool:
        """
        Check if account is locked due to failed login attempts.
        
        Returns:
            bool: True if locked, False if not locked or lock expired
        """
        if not self.locked_until:
            return False
        
        return datetime.utcnow() < self.locked_until
    
    def __repr__(self) -> str:
        """String representation for debugging."""
        return f"<User(id={self.id}, email={self.email}, username={self.username}, address={self.address})>"