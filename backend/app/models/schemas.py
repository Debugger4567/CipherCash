"""
Pydantic schemas for API request/response validation.

Defines all API data models:
- Authentication (register, login)
- Wallet operations (send, balance)
- Transactions (history, details)
- Admin operations (mint, faucet)
"""

from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional, List
from datetime import datetime


# ===== AUTHENTICATION SCHEMAS =====

class RegisterRequest(BaseModel):
    """User registration request."""
    email: EmailStr
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=8)
    
    class Config:
        json_schema_extra = {
            "example": {
                "email": "alice@example.com",
                "username": "alice",
                "password": "SecurePass123!"
            }
        }


class LoginRequest(BaseModel):
    """User login request."""
    email: EmailStr
    password: str
    
    class Config:
        json_schema_extra = {
            "example": {
                "email": "alice@example.com",
                "password": "SecurePass123!"
            }
        }


class TokenResponse(BaseModel):
    """JWT token response after login/register."""
    access_token: str
    token_type: str = "bearer"
    user_id: int
    address: str
    balance: float
    username: str
    
    class Config:
        json_schema_extra = {
            "example": {
                "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                "token_type": "bearer",
                "user_id": 1,
                "address": "CC_a1b2c3d4e5f6...",
                "balance": 100.0,
                "username": "alice"
            }
        }


class UserResponse(BaseModel):
    """User profile information."""
    id: int
    email: str
    username: str
    address: str
    balance: float
    created_at: str
    last_login: Optional[str] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "id": 1,
                "email": "alice@example.com",
                "username": "alice",
                "address": "CC_a1b2c3d4e5f6...",
                "balance": 150.5,
                "created_at": "2024-02-15T10:30:00Z",
                "last_login": "2024-02-15T14:20:00Z"
            }
        }


# ===== WALLET SCHEMAS =====

class SendTransactionRequest(BaseModel):
    """Send coins to another address."""
    to_address: str = Field(pattern=r'^CC_[a-fA-F0-9]{20,}$')
    amount: float = Field(gt=0, le=1_000_000_000)
    password: str
    memo: Optional[str] = Field(None, max_length=200)
    
    @validator('amount')
    def validate_decimal_places(cls, v):
        """Ensure max 8 decimal places."""
        decimal_str = str(v).split('.')
        if len(decimal_str) > 1 and len(decimal_str[1]) > 8:
            raise ValueError('Amount cannot have more than 8 decimal places')
        return v
    
    class Config:
        json_schema_extra = {
            "example": {
                "to_address": "CC_g7h8i9j0k1l2...",
                "amount": 25.5,
                "password": "MyPassword123!",
                "memo": "Payment for services"
            }
        }


class BalanceResponse(BaseModel):
    """Wallet balance information."""
    address: str
    confirmed_balance: float
    pending_balance: float
    total_balance: float
    next_nonce: int
    transaction_count: int
    
    class Config:
        json_schema_extra = {
            "example": {
                "address": "CC_a1b2c3d4e5f6...",
                "confirmed_balance": 150.5,
                "pending_balance": 25.0,
                "total_balance": 175.5,
                "next_nonce": 5,
                "transaction_count": 5
            }
        }


class TransactionResponse(BaseModel):
    """Transaction details."""
    tx_hash: str
    from_address: Optional[str]
    to_address: str
    amount: float
    nonce: int
    timestamp: float
    block_index: Optional[int] = None
    confirmations: int = 0
    status: str  # pending, confirmed
    
    class Config:
        json_schema_extra = {
            "example": {
                "tx_hash": "abc123def456...",
                "from_address": "CC_a1b2c3d4e5f6...",
                "to_address": "CC_g7h8i9j0k1l2...",
                "amount": 25.0,
                "nonce": 4,
                "timestamp": 1707900000.123,
                "block_index": 42,
                "confirmations": 5,
                "status": "confirmed"
            }
        }


# ===== ADMIN SCHEMAS =====

class MintRequest(BaseModel):
    """Admin coin minting request."""
    to_address: str = Field(pattern=r'^CC_[a-fA-F0-9]{20,}$')
    amount: float = Field(gt=0, le=1_000_000_000)
    password: str
    reason: Optional[str] = Field(None, max_length=200)
    
    class Config:
        json_schema_extra = {
            "example": {
                "to_address": "CC_g7h8i9j0k1l2...",
                "amount": 50000.0,
                "password": "AdminPass123!",
                "reason": "Initial distribution"
            }
        }


class FaucetRequest(BaseModel):
    """Faucet request for free coins."""
    address: Optional[str] = Field(None, pattern=r'^CC_[a-fA-F0-9]{20,}$')
    
    class Config:
        json_schema_extra = {
            "example": {
                "address": "CC_a1b2c3d4e5f6..."
            }
        }


# ===== BLOCKCHAIN SCHEMAS =====

class BlockchainInfoResponse(BaseModel):
    """Blockchain general information."""
    chain_length: int
    total_transactions: int
    total_volume: float
    difficulty: int
    mining_reward: float
    auto_mine: bool
    mempool_size: int
    mempool_capacity: int
    latest_block: dict
    
    class Config:
        json_schema_extra = {
            "example": {
                "chain_length": 43,
                "total_transactions": 156,
                "total_volume": 25000.5,
                "difficulty": 2,
                "mining_reward": 50.0,
                "auto_mine": False,
                "mempool_size": 3,
                "mempool_capacity": 1000,
                "latest_block": {
                    "index": 43,
                    "hash": "00a1b2c3d4e5...",
                    "timestamp": 1707900000.123
                }
            }
        }


class BlockResponse(BaseModel):
    """Block information."""
    index: int
    hash: str
    previous_hash: str
    nonce: int
    timestamp: float
    transactions: List[dict]
    
    class Config:
        json_schema_extra = {
            "example": {
                "index": 43,
                "hash": "00a1b2c3d4e5...",
                "previous_hash": "00f9e8d7c6b5...",
                "nonce": 4729,
                "timestamp": 1707900000.123,
                "transactions": []
            }
        }


# ===== GENERIC SCHEMAS =====

class SuccessResponse(BaseModel):
    """Generic success response."""
    success: bool = True
    message: str
    data: Optional[dict] = None


class ErrorResponse(BaseModel):
    """Generic error response."""
    success: bool = False
    error: str
    detail: str
    timestamp: float
