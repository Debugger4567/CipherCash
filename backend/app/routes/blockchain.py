"""
Blockchain routes: stats, info, blocks.

Endpoints:
- GET /blockchain/info - General blockchain information
- GET /blockchain/stats - Blockchain statistics
- GET /blockchain/blocks - Recent blocks list
- GET /blockchain/block/{index} - Specific block details
- GET /blockchain/validate - Validate blockchain integrity
- POST /blockchain/mine - Manually mine pending transactions
"""

from fastapi import APIRouter, HTTPException, Depends, Request, Query
import logging

from app.routes.auth import get_current_user
from slowapi import Limiter
from slowapi.util import get_remote_address

router = APIRouter(prefix="/blockchain", tags=["Blockchain"])
limiter = Limiter(key_func=get_remote_address)
logger = logging.getLogger(__name__)


# ===== GET BLOCKCHAIN INFO =====

@router.get("/info")
@limiter.limit("100/minute")
async def get_blockchain_info(request: Request):
    """
    Get general blockchain information (public endpoint).
    
    Returns:
    - Chain length
    - Difficulty
    - Mining reward
    - Mempool status
    - Latest block info
    """
    from app.main import blockchain
    from app.database.block_repository import get_blockchain_stats
    
    stats = get_blockchain_stats()
    latest_block = blockchain.get_latest_block()
    
    return {
        "chain_length": len(blockchain.chain),
        "total_transactions": stats['total_transactions'],
        "total_volume": stats['total_volume'],
        "difficulty": blockchain.difficulty,
        "mining_reward": blockchain.mining_reward,
        "auto_mine": blockchain.auto_mine,
        "mempool_size": len(blockchain.pending_transactions),
        "mempool_capacity": blockchain.max_pending_transactions,
        "latest_block": {
            "index": latest_block['index'],
            "hash": latest_block['hash'],
            "timestamp": latest_block['timestamp'],
            "transactions": len(latest_block['transactions'])
        }
    }


# ===== GET BLOCKCHAIN STATS =====

@router.get("/stats")
@limiter.limit("50/minute")
async def get_blockchain_stats(request: Request):
    """
    Get blockchain statistics (public endpoint).
    
    Returns:
    - Total blocks
    - Total transactions
    - Total volume
    """
    from app.database.block_repository import get_blockchain_stats
    
    stats = get_blockchain_stats()
    
    return {
        "total_blocks": stats['total_blocks'],
        "total_transactions": stats['total_transactions'],
        "total_volume": stats['total_volume']
    }


# ===== GET RECENT BLOCKS =====

@router.get("/blocks")
@limiter.limit("50/minute")
async def get_recent_blocks(
    request: Request,
    limit: int = Query(default=10, ge=1, le=100),
    offset: int = Query(default=0, ge=0)
):
    """
    Get recent blocks (public endpoint).
    
    Query params:
    - limit: Max blocks to return (1-100, default: 10)
    - offset: Number of blocks to skip (default: 0)
    
    Returns list of blocks in reverse order (newest first).
    """
    from app.main import blockchain
    
    # Get all blocks
    all_blocks = blockchain.chain
    
    # Reverse order (newest first)
    reversed_blocks = list(reversed(all_blocks))
    
    # Apply pagination
    paginated_blocks = reversed_blocks[offset:offset + limit]
    
    # Format blocks
    formatted_blocks = []
    for block in paginated_blocks:
        formatted_blocks.append({
            "index": block['index'],
            "hash": block['hash'],
            "previous_hash": block['previous_hash'],
            "nonce": block['nonce'],
            "timestamp": block['timestamp'],
            "transactions_count": len(block['transactions'])
        })
    
    return {
        "total_blocks": len(all_blocks),
        "returned": len(formatted_blocks),
        "blocks": formatted_blocks
    }


# ===== GET SPECIFIC BLOCK =====

@router.get("/block/{index}")
@limiter.limit("100/minute")
async def get_block_by_index(request: Request, index: int):
    """
    Get specific block by index (public endpoint).
    
    Returns full block details including all transactions.
    """
    from app.main import blockchain
    
    if index < 0 or index >= len(blockchain.chain):
        raise HTTPException(status_code=404, detail="Block not found")
    
    block = blockchain.chain[index]
    
    return {
        "index": block['index'],
        "hash": block['hash'],
        "previous_hash": block['previous_hash'],
        "nonce": block['nonce'],
        "timestamp": block['timestamp'],
        "transactions": block['transactions']
    }


# ===== VALIDATE BLOCKCHAIN =====

@router.get("/validate")
@limiter.limit("10/minute")
async def validate_blockchain(request: Request):
    """
    Validate entire blockchain integrity (public endpoint).
    
    Checks:
    - All block hashes are valid
    - All transactions are valid
    - Chain is properly linked
    
    Rate limit: 10 per minute (expensive operation)
    """
    from app.main import blockchain
    
    is_valid, message = blockchain.is_chain_valid()
    
    return {
        "valid": is_valid,
        "message": message,
        "blocks_checked": len(blockchain.chain)
    }


# ===== MINE PENDING TRANSACTIONS =====

@router.post("/mine")
@limiter.limit("5/minute")
async def mine_block(request: Request, current_user = Depends(get_current_user)):
    """
    Manually mine pending transactions (requires auth).
    
    - Mines all pending transactions into new block
    - Adds mining reward to miner's address
    - Saves block to database
    
    Rate limit: 5 per minute
    """
    from app.main import blockchain
    
    if len(blockchain.pending_transactions) == 0:
        raise HTTPException(status_code=400, detail="No pending transactions to mine")
    
    logger.info(f"⛏️  Mining block requested by {current_user.username}")
    
    # Mine block with user's address as miner
    new_block = blockchain.mine_pending_transactions(current_user.address)
    
    if not new_block:
        raise HTTPException(status_code=500, detail="Mining failed")
    
    logger.info(f"✅ Block #{new_block['index']} mined by {current_user.username}")
    
    return {
        "success": True,
        "message": f"Block #{new_block['index']} mined successfully",
        "block": {
            "index": new_block['index'],
            "hash": new_block['hash'],
            "nonce": new_block['nonce'],
            "transactions": len(new_block['transactions']),
            "miner": current_user.address,
            "reward": blockchain.mining_reward
        }
    }
