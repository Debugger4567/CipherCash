"""
main.py - FastAPI application entry point

Handles:
- Application startup (initialize blockchain, database)
- Application shutdown (cleanup, close connections)
- API routes (health, blockchain, transactions)
- Rate limiting (protection against spam)
- Error handling
"""

import logging
import os
from time import time
from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

# Import logging configuration
from app.logging_config import setup_logging

# Configure logging
setup_logging()
logger = logging.getLogger(__name__)

# Import database functions
from app.database.database import check_database, close_pool
from app.database.block_repository import verify_database_integrity, get_blockchain_stats

# Import blockchain
from app.blockchain.blockchain import Blockchain

# Import routes
from app.routes import auth, wallet, transactions, blockchain as blockchain_routes, admin

# Create FastAPI app
app = FastAPI(
    title="CipherCash API",
    description="""
    🪙 **CipherCash Blockchain Payment System**
    
    A secure, private blockchain for friends to send coins peer-to-peer.
    
    ## Features
    - 👤 User registration with automatic wallet generation
    - 🔐 JWT-based authentication
    - 💰 Wallet management and coin transfers
    - 📊 Transaction history and details
    - ⛓️ Blockchain info and validation
    - 🎁 Admin controls (minting, faucet distribution)
    - ⚡ Automatic mining (closed blockchain, friends only)
    
    ## Authentication
    All protected endpoints require a Bearer JWT token:
    ```
    Authorization: Bearer <your_jwt_token>
    ```
    
    ## Getting Started
    1. Register: `POST /auth/register`
    2. Login: `POST /auth/login` (returns JWT token)
    3. Get balance: `GET /wallet/balance` (requires auth)
    4. Send coins: `POST /wallet/send` (requires auth)
    
    ## Architecture
    - **Blockchain**: Closed network with auto-mining
    - **Database**: Supabase PostgreSQL
    - **Crypto**: ECDSA SECP256K1 (Bitcoin standard)
    - **Addresses**: CC_ prefix with 40-char hex (e.g., CC_A1B2C3D4...)
    """,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# ===== SETUP RATE LIMITING =====
# TEMPORARILY DISABLED FOR DEVELOPMENT
# limiter = Limiter(key_func=get_remote_address)
# app.state.limiter = limiter
# app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Add CORS middleware
# Use explicit trusted origins instead of wildcard with credentials
trusted_origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:5173,http://localhost:5174").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=trusted_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ===== REGISTER ROUTES =====
app.include_router(auth.router)
app.include_router(wallet.router)
app.include_router(transactions.router)
app.include_router(blockchain_routes.router)
app.include_router(admin.router)

# ===== DEBUG ENDPOINT (REMOVE IN PRODUCTION) =====
@app.get("/debug/users")
async def debug_get_users():
    """Debug endpoint - remove in production!"""
    # Only allow in development mode
    if os.getenv("ENV") != "development":
        raise HTTPException(status_code=403, detail="Not available")
    
    from app.database.database import execute_query_dict
    # Exclude PII - only return non-sensitive fields
    users = execute_query_dict("""
        SELECT id, username, created_at 
        FROM users 
        ORDER BY id DESC 
        LIMIT 10
    """)
    return {
        "total_users": len(users),
        "users": users
    }

# Global blockchain instance
blockchain = None


# ===== STARTUP HOOKS =====

@app.on_event("startup")
async def startup_event():
    """
    Initialize application on startup:
    1. Check database connection
    2. Verify database structure
    3. Initialize blockchain (loads from DB or creates genesis)
    4. Verify chain integrity
    """
    global blockchain
    
    logger.info("=" * 80)
    logger.info("🚀 STARTING CIPHERCASH API")
    logger.info("=" * 80)
    
    # ===== CHECK DATABASE CONNECTION =====
    logger.info("\n📂 Step 1: Checking database connection...")
    is_connected, msg = check_database()
    logger.info(msg)
    
    if not is_connected:
        logger.error("❌ Cannot start without database connection")
        raise RuntimeError("Database connection failed")
    
    # ===== VERIFY DATABASE STRUCTURE =====
    logger.info("\n📊 Step 2: Verifying database structure...")
    is_valid, msg = verify_database_integrity()
    logger.info(msg)
    
    if not is_valid:
        logger.error("❌ Database structure invalid")
        raise RuntimeError("Database integrity check failed")
    
    # ===== INITIALIZE BLOCKCHAIN =====
    logger.info("\n⛓️  Step 3: Initializing blockchain...")
    try:
        # Load admin addresses from environment
        admin_addresses = []
        admin1 = os.getenv("ADMIN1_ADDRESS")
        admin2 = os.getenv("ADMIN2_ADDRESS")
        
        if admin1:
            admin_addresses.append(admin1)
            logger.info(f"✅ Loaded ADMIN1_ADDRESS from environment")
        
        if admin2:
            admin_addresses.append(admin2)
            logger.info(f"✅ Loaded ADMIN2_ADDRESS from environment")
        
        if not admin_addresses:
            logger.warning("⚠️  No admin addresses configured (ADMIN1_ADDRESS, ADMIN2_ADDRESS not set)")
        
        blockchain = Blockchain(
            difficulty=1,
            mining_reward=50,
            auto_mine=True,  # Auto-mine enabled (closed blockchain)
            load_from_db=True,  # Load from database
            admin_addresses=admin_addresses
        )
        logger.info(f"✅ Blockchain initialized with {len(blockchain.chain)} blocks")
        if admin_addresses:
            logger.info(f"✅ Admin addresses configured: {len(admin_addresses)} admin(s)")
    except Exception as e:
        logger.error(f"❌ Failed to initialize blockchain: {e}")
        reset_on_corruption = os.getenv("RESET_CHAIN_ON_CORRUPTION", "false").lower() == "true"
        env_name = os.getenv("ENV", "prod").lower()
        allow_reset = env_name in {"dev", "development", "local"}
        if reset_on_corruption and allow_reset and "Database chain validation failed" in str(e):
            from app.database.block_repository import reset_blockchain_data
            logger.warning("⚠️  RESET_CHAIN_ON_CORRUPTION enabled (dev-only). Resetting blockchain data...")
            if reset_blockchain_data():
                blockchain = Blockchain(
                    difficulty=1,
                    mining_reward=50,
                    auto_mine=True,
                    load_from_db=True,
                    admin_addresses=admin_addresses
                )
                logger.info(f"✅ Blockchain re-initialized with {len(blockchain.chain)} blocks")
            else:
                raise
        elif reset_on_corruption and not allow_reset:
            logger.error("❌ RESET_CHAIN_ON_CORRUPTION is disabled outside dev environments")
            raise
        else:
            raise
    
    # ===== VERIFY CHAIN INTEGRITY =====
    logger.info("\n🔍 Step 4: Verifying chain integrity...")
    valid, error = blockchain.is_chain_valid()
    
    if valid:
        logger.info("✅ Chain integrity verified")
    else:
        logger.error(f"❌ Chain integrity check failed: {error}")
        raise RuntimeError(f"Chain validation failed: {error}")
    
    logger.info("\n" + "=" * 80)
    logger.info("✅ STARTUP COMPLETE - API READY")
    logger.info("=" * 80 + "\n")


# ===== SHUTDOWN HOOKS =====

@app.on_event("shutdown")
async def shutdown_event():
    """
    Graceful shutdown:
    1. Log shutdown event
    2. Close database connection pool
    3. Flush any pending transactions (optional)
    """
    logger.info("\n" + "=" * 80)
    logger.info("🛑 SHUTTING DOWN CIPHERCASH API")
    logger.info("=" * 80)
    
    logger.info("\n📂 Step 1: Closing database connections...")
    close_pool()
    logger.info("✅ Connection pool closed")
    
    logger.info("\n" + "=" * 80)
    logger.info("✅ SHUTDOWN COMPLETE")
    logger.info("=" * 80 + "\n")


# ===== HEALTH CHECK ENDPOINT =====

@app.get("/health")
async def health():
    """
    Enhanced health check endpoint.
    
    Returns comprehensive system status:
    - Database connectivity
    - Blockchain validity and chain length
    - Mempool status (size, capacity, health)
    - Overall system status (healthy/degraded/critical)
    
    Returns:
        dict: Detailed health status with database, blockchain, mempool, and system state
    """
    # ===== CHECK DATABASE =====
    db_ok, db_msg = check_database()
    
    # ===== CHECK BLOCKCHAIN VALIDITY =====
    if blockchain:
        chain_ok, chain_msg = blockchain.is_chain_valid()
        blocks = len(blockchain.chain)
        pending = len(blockchain.pending_transactions)
        max_pending = blockchain.max_pending_transactions
    else:
        chain_ok = False
        chain_msg = "Blockchain not initialized"
        blocks = 0
        pending = 0
        max_pending = 0
    
    # ===== CHECK MEMPOOL HEALTH =====
    mempool_health = "healthy"
    if blockchain and max_pending > 0:
        mempool_usage = pending / max_pending
        if mempool_usage > 0.9:
            mempool_health = "critical"
            logger.warning(f"⚠️  Mempool critical: {pending}/{max_pending} transactions")
        elif mempool_usage > 0.7:
            mempool_health = "warning"
            logger.warning(f"⚠️  Mempool warning: {pending}/{max_pending} transactions")
    
    # ===== DETERMINE OVERALL STATUS =====
    if db_ok and chain_ok and mempool_health != "critical":
        overall_status = "healthy"
    elif (db_ok and chain_ok) or mempool_health == "warning":
        overall_status = "degraded"
    else:
        overall_status = "critical"
    
    return {
        "status": overall_status,
        "timestamp": time(),
        "database": {
            "connected": db_ok,
            "message": db_msg
        },
        "blockchain": {
            "valid": chain_ok,
            "blocks": blocks,
            "pending_transactions": pending,
            "message": chain_msg
        },
        "mempool": {
            "health": mempool_health,
            "size": pending,
            "capacity": max_pending,
            "usage_percent": round((pending / max_pending * 100) if max_pending > 0 else 0, 2)
        }
    }


# ===== BLOCKCHAIN STATS ENDPOINT =====

@app.get("/blockchain/stats")
async def blockchain_stats_endpoint():
    """
    Get blockchain statistics.
    
    Returns:
        dict: Statistics (blocks, transactions, volume)
    """
    stats = get_blockchain_stats()
    
    return {
        "blocks": stats['total_blocks'],
        "transactions": stats['total_transactions'],
        "total_volume": stats['total_volume'],
        "pending_transactions": len(blockchain.pending_transactions) if blockchain else 0
    }


# ===== BLOCKCHAIN INFO ENDPOINT =====

@app.get("/blockchain/info")
async def blockchain_info():
    """
    Get blockchain information.
    
    Returns:
        dict: Chain length, mining reward, difficulty
    """
    if not blockchain:
        return {"error": "Blockchain not initialized"}
    
    return {
        "chain_length": len(blockchain.chain),
        "mining_reward": blockchain.mining_reward,
        "difficulty": blockchain.difficulty,
        "auto_mine": blockchain.auto_mine,
        "latest_block": {
            "index": blockchain.get_latest_block()['index'],
            "hash": blockchain.get_latest_block()['hash'][:16] + "...",
            "timestamp": blockchain.get_latest_block()['timestamp']
        }
    }


# ===== ERROR HANDLERS =====
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Handle unexpected errors - return 500 with generic message"""
    from fastapi.responses import JSONResponse
    
    # Log full exception server-side for debugging
    logger.exception(f"❌ Unexpected error: {exc}")
    
    # Return generic message to client without exposing details
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error"}
    )

if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=False
    )

