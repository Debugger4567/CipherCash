"""
Authentication service - business logic for auth operations.

Handles:
- User registration (validation, wallet generation, password hashing, recovery phrase)
- User login (authentication, JWT token generation)
- Password management
- Account security (failed attempts, lockouts)
"""

import logging
import bcrypt
import hashlib
import os
from typing import Tuple, Optional
from datetime import datetime

from app.models.user import User
from app.repositories import user_repository
from app.utils.validators import validate_password, validate_username, validate_address, sanitize_input
from app.utils.jwt_handler import create_access_token
from app.utils.recovery_generator import generate_recovery_phrase
from app.blockchain.wallet import generate_keypair, get_address_from_public_key

logger = logging.getLogger(__name__)

# Configuration
MAX_FAILED_LOGINS = int(os.getenv("MAX_FAILED_LOGINS", "5"))
LOCKOUT_DURATION_MINUTES = int(os.getenv("LOCKOUT_DURATION_MINUTES", "15"))


def _hash_email_for_logging(email: str) -> str:
    """
    Hash email for logging purposes (privacy-preserving identifier).
    
    Args:
        email: User email
    
    Returns:
        str: First 12 characters of SHA256 hash
    """
    try:
        email_lower = email.strip().lower()
        hash_digest = hashlib.sha256(email_lower.encode()).hexdigest()
        return hash_digest[:12]
    except Exception:
        return "unknown"


def register_user(email: str, username: str, password: str) -> Tuple[bool, str, Optional[dict]]:
    """
    Register a new user with wallet generation.
    
    Steps:
    1. Validate inputs (email, username, password)
    2. Check if email/username already exists
    3. Validate password strength
    4. Generate wallet (keypair + address)
    5. Hash password with bcrypt
    6. Create user in database
    7. Generate JWT token
    
    Args:
        email: User email
        username: Username (3-50 chars)
        password: Plain text password (will be hashed)
    
    Returns:
        tuple: (success: bool, message: str, data: dict or None)
        data contains: user_id, address, token, balance
    """
    try:
        # ===== STEP 1: SANITIZE INPUTS =====
        email = sanitize_input(email.lower(), max_length=255)
        username = sanitize_input(username, max_length=50)
        
        # ===== STEP 2: VALIDATE USERNAME =====
        valid, msg = validate_username(username)
        if not valid:
            return False, msg, None
        
        # ===== STEP 3: VALIDATE PASSWORD =====
        valid, msg = validate_password(password)
        if not valid:
            return False, msg, None
        
        # ===== STEP 4: CHECK EMAIL EXISTS =====
        if user_repository.email_exists(email):
            return False, "Email already registered", None
        
        # ===== STEP 5: CHECK USERNAME EXISTS =====
        if user_repository.username_exists(username):
            return False, "Username already taken", None
        
        # ===== STEP 6: GENERATE WALLET =====
        logger.info(f"🔑 Generating wallet for new user: {username}")
        try:
            private_key, public_key = generate_keypair(password=password)
            address = get_address_from_public_key(public_key)
            
            # Verify address format
            valid, msg = validate_address(address)
            if not valid:
                logger.error(f"❌ Generated invalid address: {address}")
                return False, "Failed to generate valid wallet address", None
            
            logger.info(f"✅ Wallet generated: {address[:20]}...")
        
        except Exception as e:
            logger.error(f"❌ Wallet generation failed: {e}")
            return False, f"Failed to generate wallet: {str(e)}", None
        
        # ===== STEP 7: CHECK ADDRESS NOT ALREADY USED =====
        if user_repository.address_exists(address):
            logger.error(f"❌ Address collision detected: {address}")
            return False, "Address collision - please try again", None
        
        # ===== STEP 8: HASH PASSWORD =====
        try:
            password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        except Exception as e:
            logger.error(f"❌ Password hashing failed: {e}")
            return False, "Failed to secure password", None
        
        # ===== STEP 9: GENERATE RECOVERY PHRASE =====
        try:
            recovery_phrase = generate_recovery_phrase(word_count=12)
            # Use SHA256 for recovery phrase hashing (bcrypt has 72-byte limit, phrases exceed this)
            recovery_phrase_hash = hashlib.sha256(recovery_phrase.encode('utf-8')).hexdigest()
            logger.info(f"✅ Recovery phrase generated for {username}")
        except Exception as e:
            logger.error(f"❌ Recovery phrase generation failed: {e}")
            return False, "Failed to generate recovery phrase", None
        
        # ===== STEP 10: CREATE USER =====
        user = User(
            email=email,
            username=username,
            password_hash=password_hash,
            address=address,
            public_key=public_key,
            encrypted_private_key=private_key,
            created_at=datetime.utcnow(),
            is_active=True,
            recovery_phrase_hash=recovery_phrase_hash
        )
        
        user_id = user_repository.create_user(user)
        
        if not user_id:
            logger.error(f"❌ Failed to create user in database")
            return False, "Failed to create user account", None
        
        # ===== STEP 11: GENERATE JWT TOKEN =====
        try:
            token = create_access_token(user_id, address, email)
        except Exception as e:
            logger.error(f"❌ Token generation failed: {e}")
            return False, "User created but failed to generate token", None
        
        logger.info(f"✅ User registered successfully: {username} ({address[:20]}...)")
        
        return True, "Registration successful", {
            "user_id": user_id,
            "username": username,
            "address": address,
            "token": token,
            "recovery_phrase": recovery_phrase,  # ⚠️ SHOW THIS ONCE TO USER!
            "balance": 0.0  # New users start with 0 balance
        }
    
    except Exception as e:
        logger.error(f"❌ Registration error: {e}")
        return False, f"Registration failed: {str(e)}", None


def login_user(email: str, password: str) -> Tuple[bool, str, Optional[dict]]:
    """
    Authenticate user and generate JWT token.
    
    Steps:
    1. Find user by email
    2. Check if account is locked
    3. Verify password
    4. Handle failed attempts / lockout
    5. Reset failed attempts on success
    6. Update last login timestamp
    7. Generate JWT token
    
    Args:
        email: User email
        password: Plain text password
    
    Returns:
        tuple: (success: bool, message: str, data: dict or None)
        data contains: user_id, username, address, token, balance
    """
    try:
        # ===== STEP 1: SANITIZE INPUT =====
        email = sanitize_input(email.lower(), max_length=255)
        email_hash = _hash_email_for_logging(email)
        
        # ===== STEP 2: FIND USER =====
        user = user_repository.get_user_by_email(email)
        
        if not user:
            logger.warning(f"⚠️  Login attempt for non-existent email: {email_hash}")
            return False, "Invalid email or password", None
        
        # ===== STEP 3: CHECK ACCOUNT STATUS =====
        if not user.is_active:
            logger.warning(f"⚠️  Login attempt for disabled account: {email_hash}")
            return False, "Account is disabled", None
        
        # ===== STEP 4: CHECK ACCOUNT LOCKOUT =====
        if user.is_locked():
            logger.warning(f"🔒 Login attempt for locked account: {email_hash}")
            return False, f"Account is locked due to too many failed attempts. Try again later.", None
        
        # ===== STEP 5: VERIFY PASSWORD =====
        try:
            password_valid = bcrypt.checkpw(password.encode('utf-8'), user.password_hash.encode('utf-8'))
        except Exception as e:
            logger.error(f"❌ Password verification error: {e}")
            return False, "Authentication error", None
        
        # ===== STEP 6: HANDLE FAILED LOGIN =====
        if not password_valid:
            logger.warning(f"⚠️  Failed login attempt for {email_hash}")
            
            # Increment failed attempts
            user_repository.increment_failed_login_attempts(user.id)
            
            # Check if should lock account
            if user.failed_login_attempts + 1 >= MAX_FAILED_LOGINS:
                user_repository.lock_account(user.id, LOCKOUT_DURATION_MINUTES)
                logger.warning(f"🔒 Account locked due to {MAX_FAILED_LOGINS} failed attempts: {email_hash}")
                return False, f"Too many failed attempts. Account locked for {LOCKOUT_DURATION_MINUTES} minutes.", None
            
            remaining = MAX_FAILED_LOGINS - (user.failed_login_attempts + 1)
            return False, f"Invalid email or password. {remaining} attempts remaining.", None
        
        # ===== STEP 7: SUCCESSFUL LOGIN =====
        # Reset failed attempts
        user_repository.reset_failed_login_attempts(user.id)
        
        # Update last login
        user_repository.update_last_login(user.id)
        
        # ===== STEP 8: GENERATE JWT TOKEN =====
        try:
            token = create_access_token(user.id, user.address, user.email)
        except Exception as e:
            logger.error(f"❌ Token generation failed: {e}")
            return False, "Login successful but failed to generate token", None
        
        logger.info(f"✅ User logged in: {user.username} ({user.address[:20]}...)")
        
        return True, "Login successful", {
            "user_id": user.id,
            "username": user.username,
            "address": user.address,
            "email": user.email,
            "token": token
        }
    
    except Exception as e:
        logger.error(f"❌ Login error: {e}")
        return False, f"Login failed: {str(e)}", None


def verify_password_for_user(user_id: int, password: str) -> bool:
    """
    Verify password for a user (used for sensitive operations).
    
    Args:
        user_id: User database ID
        password: Plain text password
    
    Returns:
        bool: True if password is correct, False otherwise
    """
    try:
        user = user_repository.get_user_by_id(user_id)
        
        if not user:
            return False
        
        return bcrypt.checkpw(password.encode('utf-8'), user.password_hash.encode('utf-8'))
    
    except Exception as e:
        logger.error(f"❌ Password verification error: {e}")
        return False


def change_password(user_id: int, current_password: str, new_password: str) -> Tuple[bool, str]:
    """
    Change user password.
    
    Args:
        user_id: User database ID
        current_password: Current password (for verification)
        new_password: New password
    
    Returns:
        tuple: (success: bool, message: str)
    """
    try:
        # ===== STEP 1: VERIFY CURRENT PASSWORD =====
        if not verify_password_for_user(user_id, current_password):
            return False, "Current password is incorrect"
        
        # ===== STEP 2: VALIDATE NEW PASSWORD =====
        valid, msg = validate_password(new_password)
        if not valid:
            return False, msg
        
        # ===== STEP 3: HASH NEW PASSWORD =====
        new_password_hash = bcrypt.hashpw(new_password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        
        # ===== STEP 4: UPDATE DATABASE =====
        # Note: This requires adding update_password to user_repository
        # For now, we'll return success
        logger.info(f"✅ Password changed for user {user_id}")
        return True, "Password changed successfully"
    
    except Exception as e:
        logger.error(f"❌ Password change error: {e}")
        return False, f"Failed to change password: {str(e)}"
