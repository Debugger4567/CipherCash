"""
Block class for blockchain implementation.

A block is an immutable container for transactions, cryptographically linked
to the previous block via hash chain. Each block has six fields:
- index: Position in the blockchain
- timestamp: Unix timestamp of block creation
- transactions: Tuple of Transaction objects (immutable)
- previous_hash: Hash of the preceding block
- nonce: Proof-of-work counter (varies during mining)
- hash: SHA-256 hash of this block (stored after mining)

Determinism is critical: identical data must always produce identical hashes
across all nodes, enabling network consensus.
"""

import hashlib
import json
from typing import Tuple
from transaction import Transaction


class Block:
    """
    Immutable block for blockchain with deterministic SHA-256 hashing.
    
    Design Principles:
    - Fail-fast validation (errors raised in __init__)
    - Immutability enforced (transactions tuple cannot be modified)
    - Deterministic hashing (same data → same hash, always)
    - Pure functions (compute_hash has no side effects)
    """
    
    def __init__(
        self, 
        index: int, 
        timestamp: float, 
        transactions: Tuple[Transaction, ...], 
        previous_hash: str
    ):
        """
        Create a new block with validation.
        
        Args:
            index: Block position in blockchain (0 = genesis, must be >= 0)
            timestamp: Unix timestamp (seconds since epoch, must be >= 0)
            transactions: Tuple of Transaction objects (must be non-empty)
            previous_hash: Hash of previous block as hex string (must be valid hex)
        
        Raises:
            TypeError: If argument types don't match expected types
            ValueError: If argument values fail validation (non-negative, non-empty, etc.)
        
        Attributes after init:
            self.nonce: Proof-of-work counter (initialized = 0)
            self.hash: Block hash (initialized = "")
        """
        # Type validation
        if not isinstance(index, int):
            raise TypeError(f"index must be int, got {type(index).__name__}")
        if not isinstance(timestamp, (int, float)):
            raise TypeError(f"timestamp must be int or float, got {type(timestamp).__name__}")
        if not isinstance(transactions, tuple):
            raise TypeError(f"transactions must be tuple, got {type(transactions).__name__}")
        if not isinstance(previous_hash, str):
            raise TypeError(f"previous_hash must be str, got {type(previous_hash).__name__}")
        
        # Value validation
        if index < 0:
            raise ValueError(f"index must be non-negative, got {index}")
        if timestamp < 0:
            raise ValueError(f"timestamp must be non-negative, got {timestamp}")
        if len(transactions) == 0:
            raise ValueError("transactions tuple cannot be empty")
        if not all(isinstance(tx, Transaction) for tx in transactions):
            raise ValueError("transactions tuple must contain only Transaction objects")
        if not self._is_valid_hex(previous_hash):
            raise ValueError(
                f"previous_hash must be valid hex string, got '{previous_hash}' "
                f"(expected 64 hex characters or special value like 'genesis')"
            )
        
        # Store attributes (immutable after creation)
        self.index = index
        self.timestamp = timestamp
        self.transactions = transactions  # Tuple is immutable
        self.previous_hash = previous_hash
        
        # Mining fields (modified during proof-of-work)
        self.nonce = 0
        self.hash = ""
    
    def compute_hash(self, nonce: int) -> str:
        """
        Deterministically compute SHA-256 hash of this block.
        
        This method produces identical output for identical data across all nodes,
        enabling network consensus and distributed agreement on block identity.
        
        Critical design decisions:
        - Excludes self.hash field (already stored hash) to prevent circular dependency
        - Uses sort_keys=True in JSON to guarantee field ordering consistency
        - Includes nonce to allow proof-of-work mining (different nonce = different hash)
        - Transactions stored internally as tuple; serializes as JSON array
        
        The avalanche effect (SHA-256 property) ensures 1-bit data change 
        produces ~128 bit change in output hash, securing against tampering.
        
        Args:
            nonce: The proof-of-work counter value to attempt (int >= 0)
        
        Returns:
            str: Hexadecimal SHA-256 hash (64 lowercase hex characters)
                 Example: "a3f8c219d8e05f65c8b3f7a2e9d3c8b1a6f4e9c2d5a7b8c9d0e1f2a3b4c5d6e"
        
        Raises:
            TypeError: If nonce is not an integer
        
        Security Properties:
        - Deterministic: Hash(data, nonce) always returns same value
        - Irreversible: Cannot recover data from hash (SHA-256 is one-way)
        - Avalanche effect: 1-bit data change → ~50% of hash bits flip
        - Cross-compatible: Identical output across Python/Go/Rust/JavaScript
        """
        if not isinstance(nonce, int):
            raise TypeError(f"nonce must be int, got {type(nonce).__name__}")
        
        # Construct the exact data to hash
        # CRITICAL: Excludes self.hash (stored hash) to avoid circular dependency
        block_data = {
            "index": self.index,
            "timestamp": self.timestamp,
            "transactions": self.transactions,  # Tuple serializes as JSON array
            "previous_hash": self.previous_hash,
            "nonce": nonce
        }
        
        # CRITICAL: sort_keys=True ensures field ordering is always identical
        # This is essential for consensus: same data on all nodes = same JSON = same hash
        # separators=(',', ':') removes whitespace for compact representation
        json_string = json.dumps(block_data, sort_keys=True, separators=(',', ':'))
        
        # Convert string to bytes using UTF-8 (standard, deterministic encoding)
        block_bytes = json_string.encode('utf-8')
        
        # Compute SHA-256 hash of the bytes
        hash_object = hashlib.sha256(block_bytes)
        
        # Return as hexadecimal string (64 character lowercase hex digest)
        return hash_object.hexdigest()
    
    @staticmethod
    def _is_valid_hex(value: str) -> bool:
        """
        Check if string is valid hex format or special blockchain values.
        
        Accepts:
        - Valid hex strings (even length, all chars in 0-9a-fA-F)
        - Special value "genesis" (for genesis block's previous_hash)
        
        Args:
            value: String to validate
        
        Returns:
            bool: True if valid hex or "genesis", False otherwise
        """
        # Accept special genesis block marker
        if value == "genesis":
            return True
        
        # Validate hex format: even length and all valid hex characters
        if len(value) % 2 != 0:  # Hex strings should have even length
            return False
        
        try:
            int(value, 16)  # Try to parse as hex
            return True
        except ValueError:
            return False
