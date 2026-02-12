"""
blockchain.py - Core blockchain implementation for CipherCash

Manages:
- Chain of blocks (immutable ledger)
- Pending transactions (mempool)
- Block creation and validation
- Proof of work mining
- Automatic mining on transaction receipt
"""

import hashlib
import time
import json
from threading import Lock


# System-level miner address for automatic block creation
SYSTEM_MINER = "CC_SYSTEM_MINER_AUTO"


class Blockchain:
    """
    A simple educational blockchain implementation with automatic mining.
    
    Attributes:
        chain: List of blocks forming the blockchain
        pending_transactions: Transactions waiting to be mined (as dicts)
        mining_reward: Reward given to miners
        difficulty: Number of leading zeros required in block hash
        auto_mine: Whether to automatically mine when transactions arrive
        _mining_lock: Thread-safe lock for concurrent mining (future-proofing)
        _is_mining: Flag indicating if mining is in progress
    """
    
    def __init__(self, difficulty=2, mining_reward=50, auto_mine=True):
        """
        Initialize a new blockchain with a genesis block.
        
        Args:
            difficulty: Number of leading zeros required in hash (default: 2)
            mining_reward: Coins awarded to miner (default: 50)
            auto_mine: Whether to automatically mine transactions (default: True)
        """
        self.chain = []
        self.pending_transactions = []
        self.mining_reward = mining_reward
        self.difficulty = difficulty
        self.auto_mine = auto_mine
        
        # Thread-safe mining mechanism
        self._mining_lock = Lock()
        self._is_mining = False
        
        # Create the first block (genesis block)
        self.create_genesis_block()
    
    
    def create_genesis_block(self):
        """
        Creates the first block in the blockchain (Block #0).
        
        The genesis block has:
        - Index: 0
        - Previous hash: "0" (no predecessor)
        - Empty transactions
        - Current timestamp
        """
        genesis_block = {
            'index': 0,
            'timestamp': time.time(),
            'transactions': [],
            'previous_hash': '0',
            'nonce': 0,
            'hash': ''
        }
        
        # Calculate hash for genesis block
        genesis_block['hash'] = self._calculate_hash(
            genesis_block['index'],
            genesis_block['timestamp'],
            genesis_block['transactions'],
            genesis_block['previous_hash'],
            genesis_block['nonce']
        )
        
        self.chain.append(genesis_block)
    
    
    def get_latest_block(self):
        """
        Returns the most recent block in the chain.
        
        Returns:
            dict: The last block in the chain
        """
        return self.chain[-1]
    
    
    def add_transaction(self, transaction_dict):
        """
        Adds a transaction to the pending transactions pool (mempool).
        
        If auto_mine is enabled, automatically mines pending transactions
        after receiving a valid transaction.
        
        The transaction will be included in the next mined block.
        
        Args:
            transaction_dict: Dictionary from Transaction.to_dict() with structure:
                {
                    "from_address": str or None (sender address),
                    "to_address": str (recipient address),
                    "amount": float (must be positive),
                    "nonce": int (transaction counter),
                    "timestamp": float (creation time),
                    "signature": str (ECDSA signature),
                    "public_key": str (sender's public key)
                }
        
        Returns:
            dict: Mined block if auto_mine triggered, or None if just queued
        """
        # ===== VALIDATION =====
        # Check required fields exist
        required_fields = ['from_address', 'to_address', 'amount', 'nonce', 'timestamp', 'signature', 'public_key']
        for field in required_fields:
            if field not in transaction_dict:
                return None
        
        # Transaction already validated by Transaction.is_valid()
        # Just add to pending pool
        self.pending_transactions.append(transaction_dict)
        
        # ===== AUTO-MINING TRIGGER =====
        if self.auto_mine:
            return self._trigger_auto_mine()
        
        return None
    
    
    def _trigger_auto_mine(self):
        """
        Internal method: Automatically mine pending transactions.
        
        Handles edge cases:
        - Prevents mining if already mining (re-entrancy guard)
        - Checks mempool isn't empty
        - Uses SYSTEM_MINER for automatic block creation
        
        Returns:
            dict: The newly mined block, or None if mining didn't occur
        """
        # ===== GUARD 1: Check if already mining =====
        # Prevents recursive mining calls and concurrent mining
        if self._is_mining:
            # Already mining, don't queue another mine
            # Transactions will be in next mine cycle
            return None
        
        # ===== GUARD 2: Check if mempool is empty =====
        # No point mining if there are no transactions
        if not self.pending_transactions:
            return None
        
        # ===== SET MINING FLAG =====
        self._is_mining = True
        
        try:
            # Mine the pending transactions with SYSTEM_MINER as miner
            mined_block = self.mine_pending_transactions(SYSTEM_MINER)
            return mined_block
        
        finally:
            # Always clear the mining flag (even if exception occurs)
            self._is_mining = False
    
    
    def calculate_block_hash(self, block):
        """
        Calculate the hash for a block dictionary (public interface).
        
        Args:
            block: Dictionary containing block data
        
        Returns:
            str: 64-character hexadecimal SHA-256 hash
        """
        return self._calculate_hash(
            block['index'],
            block['timestamp'],
            block['transactions'],
            block['previous_hash'],
            block['nonce']
        )
    
    
    def mine_block(self, block):
        """
        Performs proof-of-work mining to find a valid hash for the block.
        
        Args:
            block: Block dictionary to mine
        
        Returns:
            tuple: (nonce, hash) - The nonce and hash that satisfy difficulty
        """
        #create difficulty target (e.g., difficulty=2 → "00")
        target = '0' * self.difficulty
        
        #initialize nonce counter
        nonce = 0
        
        #brute force search for valid hash
        while True:
            #calculate hash with current nonce
            current_hash = self._calculate_hash(
                block['index'],
                block['timestamp'],
                block['transactions'],
                block['previous_hash'],
                nonce
            )
            
            #check if hash meets difficulty requirement
            if current_hash.startswith(target):
                return nonce, current_hash
            
            #hash doesn't meet requirement, try next nonce
            nonce += 1
    
    
    def mine_pending_transactions(self, miner_address):
        """
        Mines all pending transactions into a new block and adds it to the chain.
        
        Args:
            miner_address: Address to receive the mining reward
        
        Returns:
            dict: The newly mined and added block
            
        Raises:
            ValueError: If no pending transactions exist
        """
        # ===== GUARD: Check mempool not empty =====
        if not self.pending_transactions:
            raise ValueError("Cannot mine: no pending transactions")
        
        #create mining reward transaction (from_address=None for mining rewards)
        mining_reward_tx = {
            "from_address": None,
            "to_address": miner_address,
            "amount": self.mining_reward,
            "nonce": 0,
            "timestamp": time.time(),
            "signature": None,
            "public_key": None
        }
        
        #bundle all pending transactions with reward
        block_transactions = self.pending_transactions.copy()
        block_transactions.append(mining_reward_tx)
        
        #build new block
        latest_block = self.get_latest_block()
        new_block = {
            'index': latest_block['index'] + 1,
            'timestamp': time.time(),
            'transactions': block_transactions,
            'previous_hash': latest_block['hash'],
            'nonce': 0
        }
        
        #perform proof-of-work mining
        nonce, block_hash = self.mine_block(new_block)
        
        #update block with found nonce and hash
        new_block['nonce'] = nonce
        new_block['hash'] = block_hash
        
        #add mined block to chain
        self.chain.append(new_block)
        
        #clear pending transactions
        self.pending_transactions = []
        
        return new_block
    
    
    def manual_mine(self, miner_address=None):
        """
        Manually trigger mining of pending transactions.
        
        Useful when auto_mine is disabled, or for explicit control.
        
        Args:
            miner_address: Address to receive mining reward.
                          If None, uses SYSTEM_MINER.
        
        Returns:
            dict: The newly mined block
            
        Raises:
            ValueError: If no pending transactions
        """
        if miner_address is None:
            miner_address = SYSTEM_MINER
        
        # Re-entrancy check (same as auto-mine)
        if self._is_mining:
            raise RuntimeError("Mining already in progress")
        
        self._is_mining = True
        try:
            mined_block = self.mine_pending_transactions(miner_address)
            return mined_block
        finally:
            self._is_mining = False
    
    
    def is_chain_valid(self):
        """
        Validates the entire blockchain for integrity and authenticity.
        
        Returns:
            tuple: (is_valid, error_message)
        """
        #difficulty target
        target = '0' * self.difficulty
        
        #iterate through chain starting from block #1 (skip genesis)
        for i in range(1, len(self.chain)):
            current_block = self.chain[i]
            previous_block = self.chain[i - 1]
            
            #===== CHECK 1: Hash Correctness =====
            recalculated_hash = self._calculate_hash(
                current_block['index'],
                current_block['timestamp'],
                current_block['transactions'],
                current_block['previous_hash'],
                current_block['nonce']
            )
            
            if current_block['hash'] != recalculated_hash:
                return False, f"Block #{current_block['index']}: Hash mismatch (tampered data)"
            
            #===== CHECK 2: Chain Linkage =====
            if current_block['previous_hash'] != previous_block['hash']:
                return False, f"Block #{current_block['index']}: Chain linkage broken"
            
            #===== CHECK 3: Difficulty Compliance =====
            if not current_block['hash'].startswith(target):
                return False, f"Block #{current_block['index']}: Insufficient proof-of-work"
        
        #all checks passed
        return True, None
    
    
    def get_balance(self, address):
        """
        Calculates the current balance of an address.
        
        Args:
            address: The address to check balance for
        
        Returns:
            float: Current balance
        """
        balance = 0.0
        
        #scan all blocks in the blockchain
        for block in self.chain:
            #examine each transaction in the block
            for tx in block['transactions']:
                #incoming: address receives coins
                if tx['to_address'] == address:
                    balance += tx['amount']
                
                #outgoing: address sends coins (mining rewards have from_address=None)
                if tx['from_address'] == address:
                    balance -= tx['amount']
        
        return balance
    
    
    def get_transaction_count(self, address):
        """
        Counts the number of transactions sent by an address (next nonce).
        
        Args:
            address: The address to count transactions for
        
        Returns:
            int: Number of transactions sent (nonce for next transaction)
        """
        transaction_count = 0
        
        #scan all blocks in the blockchain
        for block in self.chain:
            #count transactions where this address is the sender
            for tx in block['transactions']:
                if tx['from_address'] == address:
                    transaction_count += 1
        
        return transaction_count
    
    
    def _calculate_hash(self, index, timestamp, transactions, previous_hash, nonce):
        """
        Internal hash calculation (MUST be deterministic).
        
        Args:
            index: Block number
            timestamp: Block creation time
            transactions: List of transaction dicts
            previous_hash: Hash of parent block
            nonce: Proof-of-work number
        
        Returns:
            str: Hexadecimal SHA-256 hash
        """
        #concatenate all block data in FIXED order
        block_string = (
            f"{index}"
            f"{timestamp}"
            f"{json.dumps(transactions, sort_keys=True)}"
            f"{previous_hash}"
            f"{nonce}"
        )
        
        #convert to bytes and hash
        block_bytes = block_string.encode('utf-8')
        hash_object = hashlib.sha256(block_bytes)
        
        return hash_object.hexdigest()
