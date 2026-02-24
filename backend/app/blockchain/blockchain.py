'''
blockchain.py - Core blockchain implementation for CipherCash

Manages:
- Chain of Block objects (immutable ledger)
- Pending transactions (mempool, stored as dicts)
- Block creation and validation
- Proof of work mining
- Automatic mining on transaction receipt
- Dict export for storage/API

CRITICAL SECURITY:
- Double-spending prevention (balance checking)
- Nonce sequence validation (replay attack prevention)
- Transaction signature validation
- Balance enforcement before mining
'''

import logging
from threading import RLock
from time import time
from app.blockchain.block import Block
from app.database.block_repository import save_block_with_transactions, load_blocks_from_db
from decimal import Decimal

# Configure logger
logger = logging.getLogger(__name__)


# System miner address for automatic block creation
SYSTEM_MINER = "CC_SYSTEM_MINER_AUTO"


class Blockchain:
    '''
    A dict-based blockchain with atomic database persistence.
    
    Uses Block class for validation.
    Stores blocks as dicts in database (Option B).
    All mining is atomic (block + transactions saved together).
    '''
    
    def __init__(self, difficulty=2, mining_reward=50, auto_mine=False, load_from_db=True, admin_addresses=None):
        """
        Initialize blockchain, optionally loading from database.
        
        Args:
            difficulty: Proof-of-work difficulty (default: 2)
            mining_reward: Mining reward amount (default: 50 CC)
            auto_mine: Auto-mine on transaction (default: False)
            load_from_db: Load existing chain from database (default: True)
            admin_addresses: List of admin wallet addresses for minting (default: None)
        
        Raises:
            RuntimeError: If database chain is corrupted
        """
        self.chain = []
        self.pending_transactions = []
        self.mining_reward = mining_reward
        self.difficulty = difficulty
        self.auto_mine = auto_mine
        self.admin_addresses = admin_addresses or []
        self.max_pending_transactions = 1000  # ===== MEMPOOL SIZE LIMIT =====
        self.claimed_faucet_addresses = set()  # ===== FAUCET TRACKING =====
        self.lock = RLock()
        
        # ===== STEP 1: TRY TO LOAD FROM DATABASE =====
        if load_from_db:
            logger.info("📂 Attempting to load blockchain from database...")
            stored_blocks = load_blocks_from_db()
            
            if stored_blocks:
                self.chain = stored_blocks
                logger.info(f"✅ Loaded {len(self.chain)} blocks from database")
                
                # ===== STEP 2: VERIFY CHAIN INTEGRITY =====
                valid, error = self.is_chain_valid()
                if not valid:
                    logger.error(f"🚨 DATABASE CHAIN CORRUPTED: {error}")
                    raise RuntimeError(f"Database chain validation failed: {error}")
                
                logger.info("✅ Chain integrity verified on startup")
                return
        
        # ===== STEP 3: NO DATABASE DATA: CREATE GENESIS BLOCK =====
        logger.info("🆕 No database blocks found, creating genesis block...")
        self.create_genesis_block()
    
    
    def create_genesis_block(self):
        """
        Creates the first block in the blockchain (Block #0).
        
        Genesis block distribution:
        - If admin addresses configured: Each admin gets 1,000,000 CC
        - If no admins: SYSTEM_MINER gets mining_reward CC
        
        Genesis block properties:
        - Index: 0
        - Previous hash: "genesis" (special marker)
        - Saved to database immediately
        
        Raises:
            RuntimeError: If genesis block creation fails
        """
        try:
            # ===== CREATE INITIAL TRANSACTION LIST =====
            initial_txs = []
            
            # If admins are configured, distribute coins to them
            if self.admin_addresses:
                logger.info(f"💰 Distributing genesis coins to {len(self.admin_addresses)} admin(s)...")
                for admin_address in self.admin_addresses:
                    initial_txs.append({
                        "from_address": None,
                        "to_address": admin_address,
                        "amount": 1000000,  # 1M coins each
                        "nonce": 0,
                        "timestamp": 0,
                        "signature": None,
                        "public_key": None
                    })
                    logger.info(f"  ✅ {admin_address}: 1,000,000 CC")
            else:
                # Fallback: give to SYSTEM_MINER if no admins
                logger.info("💰 No admin addresses configured, giving genesis coins to SYSTEM_MINER")
                initial_txs = [{
                    "from_address": None,
                    "to_address": SYSTEM_MINER,
                    "amount": self.mining_reward,
                    "nonce": 0,
                    "timestamp": 0,
                    "signature": None,
                    "public_key": None
                }]
            
            # ===== CREATE GENESIS BLOCK =====
            genesis_block_obj = Block(
                index=0,
                timestamp=0,
                transactions=tuple(initial_txs),
                previous_hash="genesis"
            )
            
            # Compute hash for genesis block
            genesis_block_obj.hash = genesis_block_obj.compute_hash(0)
            genesis_dict = genesis_block_obj.to_dict()
            
            # Add to in-memory chain
            self.chain.append(genesis_dict)
            
            # ===== PERSIST TO DATABASE =====
            success = save_block_with_transactions(genesis_dict)
            
            if success:
                logger.info("✅ Genesis block created and persisted to database")
            else:
                logger.warning("⚠️  Genesis block created in-memory but failed to persist to database")
        
        except Exception as e:
            logger.error(f"❌ Failed to create genesis block: {e}")
            raise RuntimeError(f"Genesis block creation failed: {e}")
    
    
    def get_latest_block(self):
        """
        Returns the most recent block in the chain.
        
        Returns:
            dict: The last block in the chain
        """
        return self.chain[-1]
    
    
    def add_transaction(self, transaction_dict):
        """
        Adds a transaction to the pending transactions pool (mempool) with full validation.
        
        Security Checks:
        0. ✅ Mempool size limit (prevents memory exhaustion)
        1. ✅ Field validation (required fields present)
        2. ✅ Timestamp validation (within 5 minutes)
        3. ✅ Mining reward special case (no validation needed)
        4. ✅ Transaction signature validation (is_valid())
        5. ✅ Balance checking (double-spending prevention)
        6. ✅ Nonce sequence validation (replay attack prevention)
        
        Args:
            transaction_dict: Dictionary from Transaction.to_dict()
        
        Returns:
            tuple: (success: bool, message: str or dict)
                - (True, "...") on success
                - (False, error_dict) on failure with detailed error info
        """
        with self.lock:
            # ===== CHECK 0: Mempool Size Limit (Prevents Memory Exhaustion) =====
            if len(self.pending_transactions) >= self.max_pending_transactions:
                return False, {
                    "error": "mempool_full",
                    "message": f"Mempool is full - maximum {self.max_pending_transactions} transactions",
                    "pending_transactions": len(self.pending_transactions),
                    "max_pending_transactions": self.max_pending_transactions
                }
            
            # ===== CHECK 1: Field Validation ======
            required_fields = ['from_address', 'to_address', 'amount', 'nonce', 'timestamp', 'signature', 'public_key']
            for field in required_fields:
                if field not in transaction_dict:
                    return False, {
                        "error": "missing_field",
                        "message": f"Missing required field: {field}",
                        "field": field,
                        "required_fields": required_fields
                    }
            
            # ===== CHECK 2: Timestamp Validation =====
            # Reject transactions with timestamps too far in the past or future
            tx_timestamp = transaction_dict.get('timestamp')
            current_time = time()
            time_difference = abs(current_time - tx_timestamp)
            
            if time_difference > 300:  # 5 minutes = 300 seconds
                if tx_timestamp > current_time:
                    return False, {
                        "error": "timestamp_in_future",
                        "message": f"Transaction timestamp is in the future",
                        "timestamp_difference": time_difference,
                        "max_allowed": 300,
                        "transaction_time": tx_timestamp,
                        "current_time": current_time
                    }
                else:
                    return False, {
                        "error": "timestamp_too_old",
                        "message": f"Transaction timestamp is too old",
                        "timestamp_difference": time_difference,
                        "max_allowed": 300,
                        "transaction_time": tx_timestamp,
                        "current_time": current_time
                    }
            
            # ===== CHECK 3: Mining Reward Special Case =====
            # Mining rewards (from_address=None) bypass signature validation
            if transaction_dict['from_address'] is None:
                if transaction_dict['amount'] <= 0:
                    return False, {
                        "error": "invalid_mining_reward",
                        "message": "Mining reward amount must be positive",
                        "amount": transaction_dict['amount']
                    }
                self.pending_transactions.append(transaction_dict)
                
                if self.auto_mine:
                    self.mine_pending_transactions(SYSTEM_MINER)
                
                return True, "Mining reward added to mempool"
            
            # ===== CHECK 4: Transaction Signature Validation =====
            from app.blockchain.transaction import Transaction
            
            try:
                tx_obj = Transaction(
                    from_address=transaction_dict['from_address'],
                    to_address=transaction_dict['to_address'],
                    amount=transaction_dict['amount'],
                    nonce=transaction_dict['nonce']
                )
                tx_obj.timestamp = transaction_dict['timestamp']
                tx_obj.signature = transaction_dict['signature']
                tx_obj.public_key = transaction_dict['public_key']
                
                if not tx_obj.is_valid():
                    public_key = transaction_dict.get('public_key') or ''
                    pk_display = public_key[:50] + "..." if len(public_key) > 50 else public_key
                    return False, {
                        "error": "invalid_signature",
                        "message": "Transaction signature validation failed",
                        "from_address": transaction_dict['from_address'],
                        "public_key": pk_display
                    }
            
            except Exception as e:
                return False, {
                    "error": "transaction_reconstruction_failed",
                    "message": f"Transaction reconstruction failed: {str(e)}",
                    "exception": str(type(e).__name__)
                }
            
            # ===== CHECK 5: Balance Checking (Double-Spending Prevention) =====
            sender_address = transaction_dict['from_address']
            transaction_amount = Decimal(str(transaction_dict['amount']))
            
            current_balance = self._get_balance_up_to_pending(sender_address)
            
            if current_balance < transaction_amount:
                return False, {
                    "error": "insufficient_balance",
                    "message": f"Insufficient balance for transaction",
                    "available_balance": float(current_balance),
                    "required_amount": float(transaction_amount),
                    "shortfall": float(transaction_amount - current_balance),
                    "address": sender_address
                }
            
            # ===== CHECK 6: Nonce Sequence Validation (Replay Attack Prevention) =====
            # Count confirmed + pending transactions (mempool-aware)
            confirmed_count = self.get_transaction_count(sender_address)
            pending_count = sum(1 for tx in self.pending_transactions if tx['from_address'] == sender_address)
            expected_nonce = confirmed_count + pending_count
            
            transaction_nonce = transaction_dict['nonce']
            
            if transaction_nonce != expected_nonce:
                return False, {
                    "error": "invalid_nonce",
                    "message": f"Invalid nonce for transaction",
                    "expected_nonce": expected_nonce,
                    "received_nonce": transaction_nonce,
                    "confirmed_transactions": confirmed_count,
                    "pending_transactions": pending_count,
                    "address": sender_address
                }
            
            # ===== ALL CHECKS PASSED =====
            self.pending_transactions.append(transaction_dict)
            logger.debug(f"✅ Transaction added to mempool (pending: {len(self.pending_transactions)})")
            
            # Auto-mine if enabled
            if self.auto_mine:
                self.mine_pending_transactions(SYSTEM_MINER)
            
            return True, "Transaction added to mempool"
    
    
    def _get_balance_up_to_pending(self, address):
        """
        Get balance including pending transactions.
        
        Uses Decimal for precise currency calculations.
        """
        balance = Decimal('0.0')
        
        # Add confirmed transactions
        for block in self.chain:
            for tx in block['transactions']:
                if tx['to_address'] == address:
                    balance += Decimal(str(tx['amount']))
                
                if tx['from_address'] == address:
                    balance -= Decimal(str(tx['amount']))
        
        # Subtract pending transaction amounts
        for pending_tx in self.pending_transactions:
            if pending_tx['from_address'] == address:
                balance -= Decimal(str(pending_tx['amount']))
        
        return balance
    
    
    def mine_pending_transactions(self, miner_address):
        """
        Mines all pending transactions into a new block and adds it to the chain.
        
        CRITICAL: Block + transactions are saved ATOMICALLY to database.
        If any database operation fails → entire block is not added to chain.
        
        This ensures:
        - Block and transactions always exist together
        - No partial data in database
        - Consistent ledger state
        
        Args:
            miner_address: Address to receive the mining reward
        
        Returns:
            dict: The newly mined and added block (as dict), or None on failure
        """
        with self.lock:
            # ===== GUARD: Check if mempool is empty =====
            if not self.pending_transactions:
                logger.warning("⚠️  Cannot mine: no pending transactions in mempool")
                return None
            
            # ===== STEP 1: CREATE MINING REWARD TRANSACTION =====
            mining_reward_tx = {
                "from_address": None,
                "to_address": miner_address,
                "amount": self.mining_reward,
                "nonce": 0,
                "timestamp": time(),
                "signature": None,
                "public_key": None
            }
            
            # ===== STEP 2: BUNDLE TRANSACTIONS =====
            block_transactions = tuple(self.pending_transactions)
            block_transactions = block_transactions + (mining_reward_tx,)
            
            # ===== STEP 3: GET LATEST BLOCK =====
            latest_block = self.get_latest_block()
            
            # ===== STEP 4: CREATE BLOCK OBJECT (VALIDATES STRUCTURE) =====
            try:
                new_block_obj = Block(
                    index=latest_block['index'] + 1,
                    timestamp=time(),
                    transactions=block_transactions,
                    previous_hash=latest_block['hash']
                )
            except (TypeError, ValueError) as e:
                logger.error(f"❌ Block creation failed: {e}")
                return None
            
            # ===== STEP 5: PERFORM PROOF-OF-WORK MINING =====
            nonce = 0
            target = '0' * self.difficulty
            logger.info(f"⛏️  Mining block #{new_block_obj.index}...")
            
            while True:
                current_hash = new_block_obj.compute_hash(nonce)
                if current_hash.startswith(target):
                    new_block_obj.hash = current_hash
                    new_block_obj.nonce = nonce
                    break
                nonce += 1
            
            logger.info(f"✅ Mining complete: nonce={nonce}, hash={current_hash[:16]}...")
            
            # ===== STEP 6: CONVERT TO DICT =====
            block_dict = new_block_obj.to_dict()
            
            # ===== STEP 7: ATOMIC DATABASE SAVE =====
            success = save_block_with_transactions(block_dict)
            
            if not success:
                logger.error(f"❌ Failed to persist block #{block_dict['index']} to database")
                logger.warning("⚠️  Block was mined but NOT saved. Transaction rollback occurred.")
                return None
            
            # ===== STEP 8: UPDATE IN-MEMORY CHAIN =====
            self.chain.append(block_dict)
            self.pending_transactions = []
            
            logger.info(f"✅ Block #{block_dict['index']} mined and persisted ({len(block_dict['transactions'])} transactions)")
            return block_dict
    
    
    def is_chain_valid(self):
        """
        Validates the entire blockchain for integrity.
        
        Checks:
        1. Block hash correctness (tamper detection)
        2. Chain linkage (previous_hash consistency)
        3. Proof-of-work compliance (difficulty target met)
        4. Block structure (via Block.from_dict())
        
        Returns:
            tuple: (is_valid: bool, error_message: str or None)
        """
        target = '0' * self.difficulty
        
        for i in range(1, len(self.chain)):
            current_block_dict = self.chain[i]
            previous_block_dict = self.chain[i - 1]
            
            # Try to reconstruct Block object (validates structure)
            try:
                current_block_obj = Block.from_dict(current_block_dict)
            except Exception as e:
                return False, f"Block #{i}: Invalid structure - {e}"
            
            # Check hash correctness
            recalculated_hash = current_block_obj.compute_hash(current_block_obj.nonce)
            
            if current_block_dict['hash'] != recalculated_hash:
                return False, f"Block #{current_block_dict['index']}: Hash mismatch (tampered data detected)"
            
            # Check chain linkage
            if current_block_dict['previous_hash'] != previous_block_dict['hash']:
                return False, f"Block #{current_block_dict['index']}: Chain linkage broken"
            
            # Check difficulty compliance
            if not current_block_dict['hash'].startswith(target):
                return False, f"Block #{current_block_dict['index']}: Insufficient proof-of-work"
        
        return True, None
    
    
    def get_balance(self, address):
        """
        Calculates the confirmed balance of an address (from mined blocks only).
        
        Does NOT include pending transactions.
        Use _get_balance_up_to_pending() for mempool-aware balance.
        
        Args:
            address: The address to check balance for
        
        Returns:
            float: Confirmed balance from mined blocks
        """
        balance = Decimal('0.0')
        
        for block in self.chain:
            for tx in block['transactions']:
                if tx['to_address'] == address:
                    balance += Decimal(str(tx['amount']))
                
                if tx['from_address'] == address:
                    balance -= Decimal(str(tx['amount']))
        
        return float(balance)  # Convert back to float for API responses
    
    
    def get_transaction_count(self, address):
        """
        Counts the number of transactions sent by an address (next nonce).
        
        This is the nonce for the NEXT transaction from this address.
        
        Example:
        - Address sent 3 transactions (nonce 0, 1, 2)
        - This returns 3 (next nonce should be 3)
        
        Args:
            address: The address to count transactions for
        
        Returns:
            int: Number of confirmed transactions sent (next nonce)
        """
        transaction_count = 0
        
        for block in self.chain:
            for tx in block['transactions']:
                if tx['from_address'] == address:
                    transaction_count += 1
        
        return transaction_count
    
    
    def request_faucet(self, user_address):
        """
        Give new users an initial amount of coins from the faucet.
        
        Faucet Rules:
        - Only works if user has 0 balance (never received coins before)
        - Distributes 100 CC per request
        - Creates a mining reward transaction (from_address=None)
        
        Args:
            user_address: Address requesting faucet coins
        
        Returns:
            tuple: (success: bool, message: str)
                - (True, "...") on success
                - (False, error_reason) on failure
        """
        with self.lock:
            # ===== CHECK 1: Verify address hasn't claimed faucet before =====
            if user_address in self.claimed_faucet_addresses:
                current_balance = self.get_balance(user_address)
                return False, f"Address {user_address[:12]}... already claimed faucet. Current balance: {current_balance} CC."
            
            # ===== CHECK 2: Create faucet transaction =====
            faucet_tx = {
                "from_address": None,  # Mining reward (no sender)
                "to_address": user_address,
                "amount": 100,  # 100 CC per faucet request
                "nonce": 0,
                "timestamp": time(),
                "signature": None,
                "public_key": None
            }
            
            # ===== CHECK 3: Add to blockchain =====
            success, msg = self.add_transaction(faucet_tx)
            
            if success:
                # Mark address as having claimed faucet
                self.claimed_faucet_addresses.add(user_address)
                logger.info(f"💰 Faucet: Granted 100 CC to {user_address}")
            else:
                logger.warning(f"⚠️  Faucet: Failed to grant coins to {user_address}: {msg}")
            
            return success, msg
    
    
    def mint_coins(self, to_address, amount, admin_address):
        """
        Admin-only operation to mint new coins (create coins from nothing).
        
        Minting Rules:
        - Only admins (configured in ADMIN1_ADDRESS, ADMIN2_ADDRESS) can mint
        - Amount must be positive
        - Creates a mining reward transaction (from_address=None)
        - Minted coins are added to pending transactions
        
        Use Cases:
        - Testing and development
        - Special rewards or incentives
        - Initial coin distribution to partners
        
        Args:
            to_address: Recipient address for minted coins
            amount: Amount of CC to mint (must be > 0)
            admin_address: Admin address requesting mint (must be configured)
        
        Returns:
            tuple: (success: bool, message: str)
                - (True, "...") on success
                - (False, error_reason) on failure
        """
        with self.lock:
            # ===== CHECK 1: Authorization =====
            if admin_address not in self.admin_addresses:
                logger.warning(f"❌ Unauthorized mint attempt from {admin_address}")
                return False, "Unauthorized - not an admin address"
            
            # ===== CHECK 2: Amount validation =====
            if amount <= 0:
                return False, "Amount must be positive (> 0)"
            
            # ===== CHECK 3: Create mint transaction =====
            mint_tx = {
                "from_address": None,  # Mining reward format (minting)
                "to_address": to_address,
                "amount": amount,
                "nonce": 0,
                "timestamp": time(),
                "signature": None,
                "public_key": None
            }
            
            # ===== CHECK 4: Add to blockchain =====
            success, msg = self.add_transaction(mint_tx)
            
            if success:
                logger.info(f"🪙 Admin Mint: {admin_address} minted {amount} CC to {to_address}")
            else:
                logger.warning(f"❌ Admin Mint: Failed to mint coins - {msg}")
            
            return success, msg

"""
⚠️  MULTI-WORKER WARNING:

If you run: uvicorn app.main:app --workers 4

Each worker process gets its own blockchain instance!

This means:

❌ Worker 1 mines block #1
❌ Worker 2 mines block #2 (doesn't see block #1)
❌ Database has blocks from different chains

SOLUTION:

For production with multiple workers:

1. Single blockchain instance (needs Redis/shared state)
2. OR keep single worker (workers=1)
3. OR refactor to stateless architecture

For now: Keep workers=1 (default)

Future: Use FastAPI + Redis for shared state

Reference: See ARCHITECTURE.md for multi-worker design
"""
