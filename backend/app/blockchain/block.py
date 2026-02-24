# (UPDATED - with Transaction dict support)

'''
Block class for blockchain implementation.

A block is an immutable container for transactions, cryptographically linked
to the previous block via hash chain. Each block has six fields:
- index: Position in the blockchain
- timestamp: Unix timestamp of block creation
- transactions: Tuple of transaction dicts (immutable)
- previous_hash: Hash of the preceding block
- nonce: Proof-of-work counter (varies during mining)
- hash: SHA-256 hash of this block (stored after mining)

Determinism is critical: identical data must always produce identical hashes
across all nodes, enabling network consensus.
'''

import hashlib
import json
import copy


class Block:
    '''
    Immutable block for blockchain with deterministic SHA-256 hashing.
    
    Design Principles:
    - Fail-fast validation (errors raised in __init__)
    - Immutability enforced (transactions tuple cannot be modified)
    - Deterministic hashing (same data → same hash, always)
    - Pure functions (compute_hash has no side effects)
    - Dict export (to_dict() for storage/API)
    '''
    
    def __init__(self, index, timestamp, transactions, previous_hash):
        '''
        Create a new block with validation.
        
        Args:
            index: Block position in blockchain (0 = genesis, must be >= 0)
            timestamp: Unix timestamp (seconds since epoch, must be >= 0)
            transactions: Tuple of transaction dicts (must be non-empty)
            previous_hash: Hash of previous block as hex string (must be valid hex)
        
        Raises:
            TypeError: If argument types don't match expected types
            ValueError: If argument values fail validation (non-negative, non-empty, etc.)
        
        Attributes after init:
            self.nonce: Proof-of-work counter (initialized = 0)
            self.hash: Block hash (initialized = "")
        '''
        #type validation
        if not isinstance(index, int) or isinstance(index, bool):
            raise TypeError(f"index must be int (not bool), got {type(index).__name__}")
        if not isinstance(timestamp, (int, float)):
            raise TypeError(f"timestamp must be int or float, got {type(timestamp).__name__}")
        if not isinstance(transactions, tuple):
            raise TypeError(f"transactions must be tuple, got {type(transactions).__name__}")
        if not isinstance(previous_hash, str):
            raise TypeError(f"previous_hash must be str, got {type(previous_hash).__name__}")
        
        #value validation
        if index < 0:
            raise ValueError(f"index must be non-negative, got {index}")
        if timestamp < 0:
            raise ValueError(f"timestamp must be non-negative, got {timestamp}")
        if len(transactions) == 0:
            raise ValueError("transactions tuple cannot be empty")
        if not all(isinstance(tx, dict) for tx in transactions):
            raise ValueError("transactions tuple must contain only dict objects (transaction dicts)")
        if not self._is_valid_hex(previous_hash):
            raise ValueError(
                f"previous_hash must be valid hex string, got '{previous_hash}' "
                f"(expected 64 hex characters or special value like 'genesis')"
            )
        
        #store attributes (immutable after creation)
        self.index = index
        self.timestamp = timestamp
        # Deep copy transactions to prevent external mutations
        self.transactions = tuple(copy.deepcopy(tx) for tx in transactions)
        self.previous_hash = previous_hash
        
        #mining fields (modified during proof-of-work)
        self.nonce = 0
        self.hash = ""

    def __repr__(self):
        hash_preview = f"{self.hash[:8]}..." if self.hash else "unmined"
        return (
            "Block("
            f"index={self.index}, "
            f"hash={hash_preview}, "
            f"nonce={self.nonce}, "
            f"tx_count={len(self.transactions)}"
            ")"
        )
    
    def compute_hash(self, nonce):
        '''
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
                 Example: "a3f8c219d8e05f65c8b3f7a2e9d3c8b1a6f4e9c2d5a7b8c9d0e1f2a3b4c5d6e7"
        
        Raises:
            TypeError: If nonce is not an integer
        
        Security Properties:
        - Deterministic: Hash(data, nonce) always returns same value
        - Irreversible: Cannot recover data from hash (SHA-256 is one-way)
        - Avalanche effect: 1-bit data change → ~50% of hash bits flip
        - Cross-compatible: Identical output across Python/Go/Rust/JavaScript
        '''
        if not isinstance(nonce, int):
            raise TypeError(f"nonce must be int, got {type(nonce).__name__}")
        if nonce < 0:
            raise ValueError(f"nonce must be >= 0, got {nonce}")
        
        #construct the exact data to hash
        #critical: excludes self.hash (stored hash) to avoid circular dependency
        block_data = {
            "index": self.index,
            "timestamp": self.timestamp,
            "transactions": self.transactions,  # tuple of transaction dicts
            "previous_hash": self.previous_hash,
            "nonce": nonce
        }
        
        #critical: sort_keys=true ensures field ordering is always identical
        #this is essential for consensus: same data on all nodes = same json = same hash
        #separators=(',', ':') removes whitespace for compact representation
        json_string = json.dumps(block_data, sort_keys=True, separators=(',', ':'))
        
        #convert string to bytes using utf-8 (standard, deterministic encoding)
        block_bytes = json_string.encode('utf-8')
        
        #compute sha-256 hash of the bytes
        hash_object = hashlib.sha256(block_bytes)
        
        #return as hexadecimal string (64 character lowercase hex digest)
        return hash_object.hexdigest()
    
    def to_dict(self):
        '''
        Convert Block object to dictionary for storage/API.
        
        Returns:
            dict: Block as dictionary with structure:
                {
                    'index': int,
                    'timestamp': float,
                    'transactions': list of transaction dicts,
                    'previous_hash': str,
                    'nonce': int,
                    'hash': str
                }
        '''
        return {
            'index': self.index,
            'timestamp': self.timestamp,
            'transactions': list(self.transactions),  # convert tuple to list for JSON
            'previous_hash': self.previous_hash,
            'nonce': self.nonce,
            'hash': self.hash
        }
    
    @staticmethod
    def from_dict(data):
        '''
        Create Block object from dictionary.
        
        Args:
            data: Dictionary with block fields
        
        Returns:
            Block: Reconstructed block object
        '''
        block = Block(
            index=data['index'],
            timestamp=data['timestamp'],
            transactions=tuple(data['transactions']),  # convert list back to tuple
            previous_hash=data['previous_hash']
        )
        block.nonce = data.get('nonce', 0)
        block.hash = data.get('hash', '')
        return block
    
    @staticmethod
    def _is_valid_hex(value):
        '''
        Check if string is valid SHA-256 hex format or special blockchain values.
    
        Accepts:
        - Valid SHA-256 hashes (exactly 64 hex characters)
        - Special value "genesis" (for genesis block's previous_hash)
    
        SHA-256 produces exactly 256 bits = 64 hex characters (4 bits per char).
    
        Examples of VALID:
        - "0000a3f8c219d8e05f65c8b3f7a2e9d3c8b1a6f4e9c2d5a7b8c9d0e1f2a3b4c" (64 chars)
        - "genesis" (special case)
    
        Examples of INVALID:
        - "aa" (too short)
        - "0000a3f8c219d8e05f65c8b3f7a2e9d3c8b1a6f4e9c2d5a7b8c9d0e1f2a3b4c00" (too long, 66 chars)
        - "zzzz..." (invalid hex characters)
    
        Args:
            value: String to validate
    
        Returns:
            bool: True if valid SHA-256 hex (64 chars) or "genesis", False otherwise
        '''
        # Accept special genesis block marker
        if value == "genesis":
            return True
    
        # Enforce exactly 64 characters (SHA-256 hash length)
        if len(value) != 64:
            return False
    
        # Validate all characters are valid hex (0-9, a-f, A-F)
        try:
            int(value, 16)
            return True
        except ValueError:
            return False
