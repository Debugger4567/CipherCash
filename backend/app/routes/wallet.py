"""
Wallet routes: balance, send coins.

Endpoints:
- GET /wallet/balance - Get current user's balance
- POST /wallet/send - Send coins to another address
- GET /wallet/{address}/balance - Get any address balance (public)
"""

from fastapi import APIRouter, HTTPException, Depends, Request
import logging

from app.models.schemas import SendTransactionRequest, BalanceResponse, SuccessResponse
from app.routes.auth import get_current_user
from app.services import transaction_service
from slowapi import Limiter
from slowapi.util import get_remote_address

router = APIRouter(prefix="/wallet", tags=["Wallet"])
limiter = Limiter(key_func=get_remote_address)
logger = logging.getLogger(__name__)


# ===== GET CURRENT USER BALANCE =====

@router.get("/balance", response_model=BalanceResponse)
@limiter.limit("100/minute")
async def get_my_balance(request: Request, current_user = Depends(get_current_user)):
    """
    Get authenticated user's wallet balance.
    
    Requires: Bearer token
    
    Returns:
    - confirmed_balance: Balance from mined blocks
    - pending_balance: Including pending transactions
    - next_nonce: For next transaction
    """
    from app.main import blockchain
    
    balance_info = transaction_service.get_balance_info(
        address=current_user.address,
        blockchain=blockchain
    )
    
    return BalanceResponse(**balance_info)


# ===== GET ANY ADDRESS BALANCE (PUBLIC) =====

@router.get("/{address}/balance", response_model=BalanceResponse)
@limiter.limit("100/minute")
async def get_address_balance(request: Request, address: str):
    """
    Get balance for any wallet address (public endpoint).
    
    No authentication required - blockchain is public!
    """
    from app.main import blockchain
    from app.utils.validators import validate_address
    
    # Validate address format
    valid, msg = validate_address(address)
    if not valid:
        raise HTTPException(status_code=400, detail=f"Invalid address: {msg}")
    
    balance_info = transaction_service.get_balance_info(
        address=address,
        blockchain=blockchain
    )
    
    return BalanceResponse(**balance_info)


# ===== SEND TRANSACTION =====

@router.post("/send")
@limiter.limit("10/minute")
async def send_coins(
    request: Request,
    data: SendTransactionRequest,
    current_user = Depends(get_current_user)
):
    """
    Send coins to another address.
    
    Requires: Bearer token
    
    Process:
    1. Validates recipient address and amount
    2. Verifies user password
    3. Signs transaction with user's private key
    4. Submits to blockchain mempool
    
    Rate limit: 10 per minute
    """
    from app.main import blockchain
    
    logger.info(f"💸 Send request: {current_user.username} → {data.to_address[:20]}... ({data.amount} CC)")
    
    success, message, result = transaction_service.create_and_sign_transaction(
        user=current_user,
        to_address=data.to_address,
        amount=data.amount,
        password=data.password,
        blockchain=blockchain
    )
    
    if not success:
        logger.warning(f"⚠️  Transaction failed: {message}")
        raise HTTPException(status_code=400, detail=message)
    
    logger.info(f"✅ Transaction submitted: {result['tx_hash'][:16]}...")
    
    return {
        "success": True,
        "message": "Transaction submitted successfully",
        "data": result
    }
