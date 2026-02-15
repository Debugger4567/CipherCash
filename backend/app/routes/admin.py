"""
Admin routes: mint coins, manage faucet.

Endpoints:
- POST /admin/mint - Mint new coins (admin only)
- POST /admin/faucet - Give faucet coins to user (admin only)
- GET /admin/users - List all users (admin only)
- POST /admin/backup - Create blockchain backup (admin only)
"""

from fastapi import APIRouter, HTTPException, Depends, Request, Query
import os
import logging

from app.models.schemas import MintRequest, FaucetRequest
from app.routes.auth import get_current_user
from app.services import auth_service
from app.repositories import user_repository
from slowapi import Limiter
from slowapi.util import get_remote_address

router = APIRouter(prefix="/admin", tags=["Admin"])
limiter = Limiter(key_func=get_remote_address)
logger = logging.getLogger(__name__)


# ===== ADMIN CHECK HELPER =====

def is_admin(user) -> bool:
    """
    Check if user is admin.
    Checks database flag first, then falls back to environment addresses.
    """
    # Check database flag first (primary method)
    if user.is_admin:
        return True
    
    # Fallback to environment variables (for legacy/manual admin setup)
    admin_addresses = [
        os.getenv("ADMIN1_ADDRESS"),
        os.getenv("ADMIN2_ADDRESS")
    ]
    admin_addresses = [addr for addr in admin_addresses if addr]  # Filter out None values
    
    return user.address in admin_addresses


def require_admin(current_user = Depends(get_current_user)):
    """Dependency to require admin privileges."""
    if not is_admin(current_user):
        logger.warning(f"⚠️  Non-admin user {current_user.username} attempted admin action")
        raise HTTPException(status_code=403, detail="Admin access required")
    return current_user


# ===== MINT COINS (ADMIN ONLY) =====

@router.post("/mint")
@limiter.limit("10/hour")
async def mint_coins(
    request: Request,
    data: MintRequest,
    current_user = Depends(require_admin)
):
    """
    Mint new coins (admin only).
    
    Creates new coins and adds them to specified address.
    
    Requires:
    - Admin privileges
    - Password verification
    
    Rate limit: 10 per hour
    """
    from app.main import blockchain
    
    # Verify admin password
    if not auth_service.verify_password_for_user(current_user.id, data.password):
        raise HTTPException(status_code=401, detail="Invalid password")
    
    logger.info(f"💰 Mint request: {current_user.username} → {data.to_address[:20]}... ({data.amount} CC)")
    
    # Mint coins
    success, message = blockchain.mint_coins(
        to_address=data.to_address,
        amount=data.amount,
        admin_address=current_user.address
    )
    
    if not success:
        logger.warning(f"⚠️  Minting failed: {message}")
        raise HTTPException(status_code=400, detail=message)
    
    logger.info(f"✅ Minted {data.amount} CC to {data.to_address[:20]}...")
    
    return {
        "success": True,
        "message": message,
        "amount": data.amount,
        "to_address": data.to_address,
        "reason": data.reason
    }


# ===== FAUCET (ADMIN ONLY) =====

@router.post("/faucet")
@limiter.limit("20/hour")
async def admin_faucet(
    request: Request,
    data: FaucetRequest,
    current_user = Depends(require_admin)
):
    """
    Give faucet coins to user (admin only).
    
    Gives 100 CC to address if balance is 0.
    
    Requires: Admin privileges
    Rate limit: 20 per hour
    """
    from app.main import blockchain
    
    # Use provided address or current user's address
    target_address = data.address if data.address else current_user.address
    
    logger.info(f"🚰 Faucet request by {current_user.username} for {target_address[:20]}...")
    
    # Request faucet
    success, message = blockchain.request_faucet(target_address)
    
    if not success:
        logger.warning(f"⚠️  Faucet failed: {message}")
        raise HTTPException(status_code=400, detail=message)
    
    logger.info(f"✅ Faucet granted to {target_address[:20]}...")
    
    return {
        "success": True,
        "message": message,
        "address": target_address,
        "amount": 100
    }


# ===== LIST ALL USERS (ADMIN ONLY) =====

@router.get("/users")
@limiter.limit("50/minute")
async def list_all_users(
    request: Request,
    current_user = Depends(require_admin),
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0)
):
    """
    List all registered users (admin only).
    
    Query params:
    - limit: Max users to return (1-500, default: 100)
    - offset: Number of users to skip (default: 0)
    
    Returns user info without sensitive data (no private keys, password hashes).
    """
    from app.main import blockchain
    
    users = user_repository.get_all_users(limit=limit, offset=offset)
    total_count = user_repository.get_user_count()
    
    # Format users (remove sensitive data)
    formatted_users = []
    for user in users:
        balance = float(blockchain.get_balance(user.address))
        
        formatted_users.append({
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "address": user.address,
            "balance": balance,
            "created_at": user.created_at.isoformat(),
            "last_login": user.last_login.isoformat() if user.last_login else None,
            "is_active": user.is_active
        })
    
    return {
        "total_users": total_count,
        "returned": len(formatted_users),
        "users": formatted_users
    }


# ===== CREATE BLOCKCHAIN BACKUP (ADMIN ONLY) =====

@router.post("/backup")
@limiter.limit("5/hour")
async def create_backup(
    request: Request,
    current_user = Depends(require_admin)
):
    """
    Create blockchain backup (admin only).
    
    Exports entire blockchain to JSON file.
    
    Rate limit: 5 per hour
    """
    from app.database.block_repository import export_blockchain_backup
    
    logger.info(f"💾 Backup requested by {current_user.username}")
    
    success, result = export_blockchain_backup()
    
    if not success:
        logger.error(f"❌ Backup failed: {result}")
        raise HTTPException(status_code=500, detail=result)
    
    logger.info(f"✅ Backup created: {result}")
    
    return {
        "success": True,
        "message": "Backup created successfully",
        "filename": result
    }
