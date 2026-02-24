"""
Authentication routes: register, login, /me.

Endpoints:
- POST /auth/register - Create new user account
- POST /auth/login - Login and get JWT token
- GET /auth/me - Get current user info (requires auth)
"""

from fastapi import APIRouter, HTTPException, Depends, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import logging
import hashlib

from app.models.schemas import RegisterRequest, LoginRequest, TokenResponse, UserResponse
from app.services import auth_service
from app.repositories import user_repository
from app.utils.jwt_handler import verify_token
from slowapi import Limiter
from slowapi.util import get_remote_address

router = APIRouter(prefix="/auth", tags=["Authentication"])
security = HTTPBearer()
limiter = Limiter(key_func=get_remote_address)
logger = logging.getLogger(__name__)


def _hash_email_for_logging(email: str) -> str:
    """Hash email for logging purposes (privacy-preserving identifier)."""
    try:
        email_lower = email.strip().lower()
        hash_digest = hashlib.sha256(email_lower.encode()).hexdigest()
        return hash_digest[:12]
    except Exception:
        return "unknown"


# ===== DEPENDENCY: GET CURRENT USER =====

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """
    Dependency to extract and verify current user from JWT token.
    
    Use in routes like: current_user = Depends(get_current_user)
    """
    token = credentials.credentials
    payload = verify_token(token)
    
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    
    user_id = int(payload.get("sub"))
    user = user_repository.get_user_by_id(user_id)
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Account is disabled")
    
    return user


# ===== REGISTER ENDPOINT =====

@router.post("/register", response_model=TokenResponse)
# @limiter.limit("5/hour")  # DISABLED FOR DEVELOPMENT
async def register(request: Request, data: RegisterRequest):
    """
    Register new user account.
    
    - Validates email, username, password
    - Generates wallet (keypair + address)
    - Hashes password
    - Saves to database
    - Returns JWT token
    
    Rate limit: 5 per hour per IP
    """
    email_hash = _hash_email_for_logging(data.email)
    logger.info(f"📝 Registration attempt: {email_hash}")
    
    success, message, result = auth_service.register_user(
        email=data.email,
        username=data.username,
        password=data.password
    )
    
    if not success:
        logger.warning(f"⚠️  Registration failed: {message}")
        raise HTTPException(status_code=400, detail=message)
    
    logger.info(f"✅ User registered: {data.username}")
    
    return TokenResponse(
        access_token=result["token"],
        token_type="bearer",
        user_id=result["user_id"],
        address=result["address"],
        balance=result["balance"],
        username=result["username"]
    )


# ===== LOGIN ENDPOINT =====

@router.post("/login", response_model=TokenResponse)
# @limiter.limit("10/minute")  # DISABLED FOR DEVELOPMENT
async def login(request: Request, data: LoginRequest):
    """
    Login existing user.
    
    - Finds user by email
    - Verifies password
    - Checks account lockout
    - Updates last login
    - Returns JWT token
    
    Rate limit: 10 per minute per IP
    """
    logger.info(f"🔐 Login attempt: {data.email}")
    
    success, message, result = auth_service.login_user(
        email=data.email,
        password=data.password
    )
    
    if not success:
        logger.warning(f"⚠️  Login failed: {message}")
        raise HTTPException(status_code=401, detail=message)
    
    # Get blockchain instance to fetch balance
    from app.main import blockchain
    balance = float(blockchain.get_balance(result["address"]))
    
    logger.info(f"✅ User logged in: {result['username']}")
    
    return TokenResponse(
        access_token=result["token"],
        token_type="bearer",
        user_id=result["user_id"],
        address=result["address"],
        balance=balance,
        username=result["username"]
    )


# ===== GET CURRENT USER INFO =====

@router.get("/me", response_model=UserResponse)
@limiter.limit("100/minute")
async def get_me(request: Request, current_user = Depends(get_current_user)):
    """
    Get current authenticated user information.
    
    Requires: Bearer token in Authorization header
    
    Returns user profile with current balance.
    """
    # Get blockchain instance to fetch current balance
    from app.main import blockchain
    balance = float(blockchain.get_balance(current_user.address))
    
    return UserResponse(
        id=current_user.id,
        email=current_user.email,
        username=current_user.username,
        address=current_user.address,
        balance=balance,
        created_at=current_user.created_at.isoformat(),
        last_login=current_user.last_login.isoformat() if current_user.last_login else None
    )
