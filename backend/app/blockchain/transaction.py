"""
transaction.py - Transaction management for CipherCash

Handles:
- Creating transactions
- Validating transactions
- Signing transactions
- Serializing/deserializing transactions
- Transaction hash calculation (tx_hash included in dict)
"""

import hashlib
import json
import base64
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.backends import default_backend


class Transaction:
    """
    Represents a single transaction on the CipherCash blockchain.
    
    Attributes:
        from_address: Sender address (None for mining rewards)
        to_address: Recipient address
        amount: Amount to send (CC)
        nonce: Transaction sequence number (prevents replay attacks)
        timestamp: Unix timestamp
        signature: Digital signature (base64)
        public_key: Sender's public key (PEM format)
        tx_hash: SHA-256 hash of transaction (calculated automatically)
    """
    
    def __init__(self, from_address, to_address, amount, nonce):
        """
        Create a new transaction.
        
        Args:
            from_address: Sender address
            to_address: Recipient address
            amount: Amount to send
            nonce: Transaction sequence number
        """
        self.from_address = from_address
        self.to_address = to_address
        self.amount = amount
        self.nonce = nonce
        self.timestamp = None
        self.signature = None
        self.public_key = None
        self.tx_hash = None  # Will be calculated when converted to dict
    
    
    def sign(self, private_key, password=None):
        """
        Sign the transaction with the sender's private key.
        
        Args:
            private_key: Sender's private key (PEM format)
            password: Password for encrypted private keys (optional)
        """
        from cryptography.hazmat.primitives import serialization
        
        try:
            # Load private key
            if isinstance(private_key, str):
                if password:
                    private_key = serialization.load_pem_private_key(
                        private_key.encode(),
                        password=password.encode(),
                        backend=default_backend()
                    )
                else:
                    private_key = serialization.load_pem_private_key(
                        private_key.encode(),
                        password=None,
                        backend=default_backend()
                    )
            
            # Create transaction message (without signature)
            message = self._get_transaction_message()
            
            # Sign the message
            signature = private_key.sign(
                message.encode(),
                padding.PSS(
                    mgf=padding.MGF1(hashes.SHA256()),
                    salt_length=padding.PSS.MAX_LENGTH
                ),
                hashes.SHA256()
            )
            
            # Store signature as base64
            self.signature = base64.b64encode(signature).decode()
        
        except Exception as e:
            raise ValueError(f"Failed to sign transaction: {e}")
    
    
    def is_valid(self):
        """
        Validate the transaction signature.
        
        Returns:
            bool: True if signature is valid, False otherwise
        """
        # Mining rewards (from_address=None) are always valid
        if self.from_address is None:
            return True
        
        if not self.signature or not self.public_key:
            return False
        
        try:
            from cryptography.hazmat.primitives import serialization
            
            # Load public key
            public_key = serialization.load_pem_public_key(
                self.public_key.encode(),
                backend=default_backend()
            )
            
            # Get transaction message (same as when signing)
            message = self._get_transaction_message()
            
            # Verify signature
            signature_bytes = base64.b64decode(self.signature)
            public_key.verify(
                signature_bytes,
                message.encode(),
                padding.PSS(
                    mgf=padding.MGF1(hashes.SHA256()),
                    salt_length=padding.PSS.MAX_LENGTH
                ),
                hashes.SHA256()
            )
            
            return True
        
        except Exception:
            return False
    
    
    def _get_transaction_message(self):
        """
        Get the message that gets signed (excludes signature itself).
        
        Returns:
            str: Serialized transaction data (excluding signature)
        """
        # Create dict without signature for signing
        data = {
            "from_address": self.from_address,
            "to_address": self.to_address,
            "amount": self.amount,
            "nonce": self.nonce,
            "timestamp": self.timestamp
        }
        
        # Serialize consistently
        return json.dumps(data, sort_keys=True)
    
    
    def calculate_hash(self):
        """
        Calculate SHA-256 hash of transaction.
        
        Hash includes all transaction data (including signature).
        This is used for transaction ID in database.
        
        Returns:
            str: SHA-256 hash (hex)
        """
        tx_json = json.dumps(self.to_dict(), sort_keys=True)
        return hashlib.sha256(tx_json.encode('utf-8')).hexdigest()
    
    
    def to_dict(self):
        """
        Convert transaction to dictionary for storage/transmission.
        
        IMPORTANT: Automatically calculates and includes tx_hash!
        
        Returns:
            dict: Transaction dictionary with tx_hash
        """
        # Calculate hash if not already done
        if self.tx_hash is None:
            # Temporarily create dict without hash for calculation
            temp_dict = {
                "from_address": self.from_address,
                "to_address": self.to_address,
                "amount": self.amount,
                "nonce": self.nonce,
                "timestamp": self.timestamp,
                "signature": self.signature,
                "public_key": self.public_key
            }
            temp_json = json.dumps(temp_dict, sort_keys=True)
            self.tx_hash = hashlib.sha256(temp_json.encode('utf-8')).hexdigest()
        
        return {
            "from_address": self.from_address,
            "to_address": self.to_address,
            "amount": self.amount,
            "nonce": self.nonce,
            "timestamp": self.timestamp,
            "signature": self.signature,
            "public_key": self.public_key,
            "tx_hash": self.tx_hash  # ✅ NOW INCLUDED IN DICT
        }
    
    
    @staticmethod
    def from_dict(tx_dict):
        """
        Create transaction from dictionary.
        
        Args:
            tx_dict: Transaction dictionary
        
        Returns:
            Transaction: Reconstructed transaction object
        """
        tx = Transaction(
            from_address=tx_dict['from_address'],
            to_address=tx_dict['to_address'],
            amount=tx_dict['amount'],
            nonce=tx_dict['nonce']
        )
        tx.timestamp = tx_dict.get('timestamp')
        tx.signature = tx_dict.get('signature')
        tx.public_key = tx_dict.get('public_key')
        tx.tx_hash = tx_dict.get('tx_hash')
        
        return tx
    
    
    def __repr__(self):
        """String representation"""
        return (
            f"Transaction("
            f"from={self.from_address[:12] if self.from_address else 'None'}..., "
            f"to={self.to_address[:12]}..., "
            f"amount={self.amount}, "
            f"nonce={self.nonce}"
            f")"
        )


# ===== TESTING =====
if __name__ == "__main__":
    # ✅ FIXED: Import the missing function
    from app.blockchain.wallet import generate_keypair, get_address_from_public_key
    from time import time
    
    print("=" * 60)
    print("🧪 TRANSACTION VALIDATION TEST")
    print("=" * 60)
    
    # Generate two wallets
    alice_private, alice_public = generate_keypair(password="alice_pass")
    bob_private, bob_public = generate_keypair(password="bob_pass")
    
    alice_address = get_address_from_public_key(alice_public)
    bob_address = get_address_from_public_key(bob_public)
    
    print(f"\nAlice's address: {alice_address}")
    print(f"Bob's address: {bob_address}")
    
    
    # ===== TEST 1: Valid Transaction =====
    print("\n" + "=" * 60)
    print("✅ TEST 1: Valid Transaction")
    print("=" * 60)
    
    tx1 = Transaction(alice_address, bob_address, 10.5, nonce=0)
    tx1.timestamp = time()
    print(f"Created: {tx1}")
    
    tx1.sign(alice_private, password="alice_pass")
    tx1.public_key = alice_public
    print(f"Signed ✓")
    
    is_valid = tx1.is_valid()
    print(f"Valid? {is_valid}")
    if is_valid:
        print("✅ PASSED: Transaction valid!\n")
    else:
        print("❌ FAILED: Should be valid!\n")
    
    
    # ===== TEST 2: Tampered Amount =====
    print("\n" + "=" * 60)
    print("❌ TEST 2: Tampered Amount")
    print("=" * 60)
    
    tx2 = Transaction(alice_address, bob_address, 10.5, nonce=1)
    tx2.timestamp = time()
    tx2.sign(alice_private, password="alice_pass")
    tx2.public_key = alice_public
    
    print(f"Original amount: 10.5")
    tx2.amount = 1000.0
    print(f"Tampered amount: 1000.0")
    
    is_valid = tx2.is_valid()
    print(f"Valid? {is_valid}")
    if not is_valid:
        print("✅ PASSED: Correctly rejected tampered transaction!\n")
    else:
        print("❌ FAILED: Should reject tampered amount!\n")
    
    
    # ===== TEST 3: Wrong Public Key =====
    print("\n" + "=" * 60)
    print("❌ TEST 3: Wrong Public Key")
    print("=" * 60)
    
    tx3 = Transaction(alice_address, bob_address, 5.0, nonce=2)
    tx3.timestamp = time()
    tx3.sign(alice_private, password="alice_pass")
    tx3.public_key = bob_public
    
    print(f"Sender: {alice_address}")
    print(f"Using public key from: {bob_address}")
    
    is_valid = tx3.is_valid()
    print(f"Valid? {is_valid}")
    if not is_valid:
        print("✅ PASSED: Correctly rejected wrong public key!\n")
    else:
        print("❌ FAILED: Should reject wrong key!\n")
    
    
    # ===== TEST 4: Mining Reward =====
    print("\n" + "=" * 60)
    print("✅ TEST 4: Mining Reward (no signature needed)")
    print("=" * 60)
    
    mining_reward = Transaction(None, bob_address, 50, nonce=0)
    mining_reward.timestamp = time()
    print(f"Mining reward: {mining_reward}")
    print(f"Sender: None (mining reward)")
    print(f"No signature needed!")
    
    is_valid = mining_reward.is_valid()
    print(f"Valid? {is_valid}")
    if is_valid:
        print("✅ PASSED: Mining reward valid!\n")
    else:
        print("❌ FAILED: Mining reward should be valid!\n")
    
    
    # ===== TEST 5: to_dict / from_dict =====
    print("\n" + "=" * 60)
    print("🔄 TEST 5: Serialization (to_dict / from_dict)")
    print("=" * 60)
    
    tx5 = Transaction(alice_address, bob_address, 7.5, nonce=5)
    tx5.timestamp = time()
    tx5.sign(alice_private, password="alice_pass")
    tx5.public_key = alice_public
    
    tx_dict = tx5.to_dict()
    print(f"Converted to dict ✓")
    print(f"  tx_hash in dict: {tx_dict.get('tx_hash', 'MISSING')[:16]}...")
    
    tx5_restored = Transaction.from_dict(tx_dict)
    print(f"Restored from dict ✓")
    
    is_valid = tx5_restored.is_valid()
    print(f"Restored transaction valid? {is_valid}")
    if is_valid:
        print("✅ PASSED: Serialization roundtrip works!\n")
    else:
        print("❌ FAILED: Restored transaction should be valid!\n")
    
    
    print("=" * 60)
    print("✅ ALL TESTS COMPLETED!")
    print("=" * 60)