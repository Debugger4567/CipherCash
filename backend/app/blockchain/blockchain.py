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
from threading import Lock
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
    
    def __init__(self, difficulty=2, mining_reward=50, auto_mine=False, load_from_db=True):
        """
        Initialize blockchain, optionally loading from database.
        
        Args:
            difficulty: Proof-of-work difficulty (default: 2)
            mining_reward: Mining reward amount (default: 50 CC)
            auto_mine: Auto-mine on transaction (default: False)
            load_from_db: Load existing chain from database (default: True)
        
        Raises:
            RuntimeError: If database chain is corrupted
        """
        self.chain = []
        self.pending_transactions = []
        self.mining_reward = mining_reward
        self.difficulty = difficulty
        self.auto_mine = auto_mine
        self.lock = Lock()
        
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
        
        Genesis block:
        - Index: 0
        - Previous hash: "genesis" (special marker)
        - Contains initial mining reward
        - Saved to database immediately
        
        Raises:
            RuntimeError: If genesis block creation fails
        """
        try:
            genesis_block_obj = Block(
                index=0,
                timestamp=0,
                transactions=({
                    "from_address": None,
                    "to_address": SYSTEM_MINER,
                    "amount": self.mining_reward,
                    "nonce": 0,
                    "timestamp": 0,
                    "signature": None,
                    "public_key": None
                },),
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
        1. ✅ Field validation (required fields present)
        2. ✅ Mining reward special case (no validation needed)
        3. ✅ Transaction signature validation (is_valid())
        4. ✅ Balance checking (double-spending prevention)
        5. ✅ Nonce sequence validation (replay attack prevention)
        
        Args:
            transaction_dict: Dictionary from Transaction.to_dict()
        
        Returns:
            tuple: (success: bool, message: str)
                - (True, "...") on success
                - (False, error_reason) on failure
        """
        with self.lock:
            # ===== CHECK 1: Field Validation =====
            required_fields = ['from_address', 'to_address', 'amount', 'nonce', 'timestamp', 'signature', 'public_key']
            for field in required_fields:
                if field not in transaction_dict:
                    return False, f"Missing required field: {field}"
            
            # ===== CHECK 2: Mining Reward Special Case =====
            # Mining rewards (from_address=None) bypass signature validation
            if transaction_dict['from_address'] is None:
                if transaction_dict['amount'] <= 0:
                    return False, "Mining reward amount must be positive"
                self.pending_transactions.append(transaction_dict)
                
                if self.auto_mine:
                    self.mine_pending_transactions(SYSTEM_MINER)
                
                return True, "Mining reward added to mempool"
            
            # ===== CHECK 3: Transaction Signature Validation =====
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
                    return False, "Transaction signature validation failed"
            
            except Exception as e:
                return False, f"Transaction reconstruction failed: {str(e)}"
            
            # ===== CHECK 4: Balance Checking (Double-Spending Prevention) =====
            sender_address = transaction_dict['from_address']
            transaction_amount = transaction_dict['amount']
            
            current_balance = self._get_balance_up_to_pending(sender_address)
            
            if current_balance < transaction_amount:
                return False, (
                    f"Insufficient balance. "
                    f"Balance: {current_balance} CC, "
                    f"Attempting to send: {transaction_amount} CC"
                )
            
            # ===== CHECK 5: Nonce Sequence Validation (Replay Attack Prevention) =====
            # Count confirmed + pending transactions (mempool-aware)
            confirmed_count = self.get_transaction_count(sender_address)
            pending_count = sum(1 for tx in self.pending_transactions if tx['from_address'] == sender_address)
            expected_nonce = confirmed_count + pending_count
            
            transaction_nonce = transaction_dict['nonce']
            
            if transaction_nonce != expected_nonce:
                return False, (
                    f"Invalid nonce. "
                    f"Expected: {expected_nonce}, "
                    f"Got: {transaction_nonce}"
                )
            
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
