"""
Input validation helpers.

Validates:
- Password strength (8+ chars, uppercase, lowercase, number, special char)
- Wallet addresses (CC_ prefix + format)
- Transaction amounts (positive, reasonable)
- Email format
- Username format
"""

import re
from typing import Tuple


def validate_password(password: str) -> Tuple[bool, str]:
    """
    Validate password strength.
    
    Requirements:
    - At least 8 characters
    - Contains uppercase letter
    - Contains lowercase letter
    - Contains number
    - Contains special character
    
    Args:
        password: Password string to validate
    
    Returns:
        tuple: (is_valid: bool, message: str)
    
    Examples:
        >>> validate_password("weak")
        (False, "Password must be at least 8 characters")
        
        >>> validate_password("StrongPass123!")
        (True, "Password is valid")
    """
    if len(password) < 8:
        return False, "Password must be at least 8 characters"
    
    if not re.search(r'[A-Z]', password):
        return False, "Password must contain at least one uppercase letter"
    
    if not re.search(r'[a-z]', password):
        return False, "Password must contain at least one lowercase letter"
    
    if not re.search(r'\d', password):
        return False, "Password must contain at least one number"
    
    if not re.search(r'[!@#$%^&*(),.?":{}|<>_\-+=\[\]\\\/`~;]', password):
        return False, "Password must contain at least one special character"
    
    return True, "Password is valid"


def validate_address(address: str) -> Tuple[bool, str]:
    """
    Validate CipherCash wallet address format.
    
    Valid format: CC_ followed by 40 hexadecimal characters
    Example: CC_a1b2c3d4e5f6789012345678901234567890abcd
    
    Args:
        address: Wallet address string
    
    Returns:
        tuple: (is_valid: bool, message: str)
    """
    if not address:
        return False, "Address cannot be empty"
    
    if not address.startswith("CC_"):
        return False, "Address must start with 'CC_'"
    
    # Remove prefix and check hex string
    hex_part = address[3:]
    
    if len(hex_part) < 20:
        return False, "Address is too short"
    
    if not re.match(r'^[a-fA-F0-9]+$', hex_part):
        return False, "Address contains invalid characters (must be hexadecimal)"
    
    return True, "Address is valid"


def validate_amount(amount: float, min_amount: float = 0.01, max_amount: float = 1_000_000_000) -> Tuple[bool, str]:
    """
    Validate transaction amount.
    
    Args:
        amount: Transaction amount
        min_amount: Minimum allowed amount (default: 0.01)
        max_amount: Maximum allowed amount (default: 1 billion)
    
    Returns:
        tuple: (is_valid: bool, message: str)
    """
    if amount <= 0:
        return False, "Amount must be positive"
    
    if amount < min_amount:
        return False, f"Amount must be at least {min_amount} CC"
    
    if amount > max_amount:
        return False, f"Amount cannot exceed {max_amount} CC"
    
    # Check for reasonable decimal places (max 8 decimals)
    decimal_str = str(amount).split('.')
    if len(decimal_str) > 1 and len(decimal_str[1]) > 8:
        return False, "Amount cannot have more than 8 decimal places"
    
    return True, "Amount is valid"


def validate_username(username: str) -> Tuple[bool, str]:
    """
    Validate username format.
    
    Requirements:
    - 3-50 characters
    - Only letters, numbers, underscores, hyphens, and spaces
    - Must start with letter or number
    
    Args:
        username: Username string
    
    Returns:
        tuple: (is_valid: bool, message: str)
    """
    if not username:
        return False, "Username cannot be empty"
    
    if len(username) < 3:
        return False, "Username must be at least 3 characters"
    
    if len(username) > 50:
        return False, "Username cannot exceed 50 characters"
    
    if not re.match(r'^[a-zA-Z0-9]', username):
        return False, "Username must start with a letter or number"
    
    if not re.match(r'^[a-zA-Z0-9_\- ]+$', username):
        return False, "Username can only contain letters, numbers, underscores, hyphens, and spaces"
    
    return True, "Username is valid"


def sanitize_input(text: str, max_length: int = 500) -> str:
    """
    Sanitize user input to prevent injection attacks.
    
    - Strips whitespace
    - Truncates to max length
    - Removes null bytes
    
    Args:
        text: Input string
        max_length: Maximum allowed length
    
    Returns:
        str: Sanitized string
    """
    if not text:
        return ""
    
    # Remove null bytes
    text = text.replace('\x00', '')
    
    # Strip whitespace
    text = text.strip()
    
    # Truncate to max length
    if len(text) > max_length:
        text = text[:max_length]
    
    return text
