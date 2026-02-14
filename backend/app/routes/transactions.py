"""
Transaction routes: history, details, pending.

Endpoints:
- GET /transactions/history - Get current user's transaction history
- GET /transactions/{tx_hash} - Get transaction details by hash
- GET /transactions/pending - Get all pending transactions (mempool)
"""

from fastapi import APIRouter, HTTPException, Depends, Request, Query
import logging
from typing import Optional

from app.routes.auth import get_current_user
from app.services import transaction_service
from slowapi import Limiter
from slowapi.util import get_remote_address

router = APIRouter(prefix="/transactions", tags=["Transactions"])
limiter = Limiter(key_func=get_remote_address)
logger = logging.getLogger(__name__)


# ===== GET USER TRANSACTION HISTORY =====

@router.get("/history")
@limiter.limit("50/minute")
async def get_my_transaction_history(
    request: Request,
    current_user = Depends(get_current_user),
    limit: int = Query(default=50, ge=1, le=100)
):
    """
    Get authenticated user's transaction history.
    
    Requires: Bearer token
    
    Returns list of transactions (sent + received) including:
    - Confirmed transactions (from blockchain)
    - Pending transactions (from mempool)
    
    Query params:
    - limit: Max transactions to return (1-100, default: 50)
    """
    from app.main import blockchain
    
    transactions = transaction_service.get_transaction_history(
        address=current_user.address,
        blockchain=blockchain,
        limit=limit
    )
    
    return {
        "address": current_user.address,
        "total": len(transactions),
        "transactions": transactions
    }


# ===== GET TRANSACTION BY HASH =====

@router.get("/{tx_hash}")
@limiter.limit("100/minute")
async def get_transaction_details(request: Request, tx_hash: str):
    """
    Get transaction details by hash (public endpoint).
    
    No authentication required.
    
    Returns transaction info including:
    - Basic details (from, to, amount, nonce)
    - Block info (if confirmed)
    - Status (confirmed/pending)
    - Confirmations count
    """
    from app.main import blockchain
    
    transaction = transaction_service.get_transaction_by_hash(
        tx_hash=tx_hash,
        blockchain=blockchain
    )
    
    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    
    return transaction


# ===== GET PENDING TRANSACTIONS (MEMPOOL) =====

@router.get("/pending")
@limiter.limit("50/minute")
async def get_pending_transactions(request: Request):
    """
    Get all pending transactions in mempool (public endpoint).
    
    No authentication required.
    
    Returns:
    - List of unconfirmed transactions
    - Mempool size and capacity
    - Auto-mine status
    """
    from app.main import blockchain
    
    pending_txs = []
    
    for tx in blockchain.pending_transactions:
        from time import time
        age_seconds = time() - tx['timestamp']
        
        pending_txs.append({
            "tx_hash": tx.get('tx_hash', 'unknown'),
            "from_address": tx['from_address'],
            "to_address": tx['to_address'],
            "amount": tx['amount'],
            "nonce": tx.get('nonce', 0),
            "timestamp": tx['timestamp'],
            "age_seconds": age_seconds
        })
    
    return {
        "pending_count": len(pending_txs),
        "max_capacity": blockchain.max_pending_transactions,
        "auto_mine_enabled": blockchain.auto_mine,
        "transactions": pending_txs
    }
