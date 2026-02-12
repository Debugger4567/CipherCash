"""
transaction.py - Transaction management for CipherCash

Handles:
- Creating transactions
- Validating transactions
- Signing transactions
- Serializing/deserializing transactions
"""

import time
import hashlib
import json
from app.blockchain.wallet import verify_signature, get_address_from_public_key, sign_transaction


class Transaction:
    """
    Represents a single transaction on the CipherCash blockchain.
    
    A transaction transfers coins from sender to receiver and must be signed
    to prove authorization.
    """
    
    def __init__(self, from_address, to_address, amount, nonce):
        """
        Creates transaction object.
        
        Args:
            from_address: Sender's wallet address or None for mining reward
            to_address: Recipient's wallet address
            amount: Amount of CipherCash coins
            nonce: Sender's transaction counter
        """
        self.from_address = from_address
        self.to_address = to_address
        self.amount = amount
        self.nonce = nonce
        self.timestamp = time.time()
        
        # Added later by sender
        self.signature = None
        self.public_key = None
    
    
    def to_string_for_signing(self):
        """
        Returns deterministic string for signing.
        
        Format: "FROM->TO->AMOUNT->NONCE->TIMESTAMP"
        
        Must always produce identical output for identical data.
        Sender signs this string, verifier recreates it.
        Any change → signature fails.
        """
        return f"{self.from_address}->{self.to_address}->{self.amount}->{self.nonce}->{self.timestamp}"
    
    
    def calculate_hash(self):
        """
        Creates transaction ID by hashing all fields.
        
        Uses JSON serialization for future-proof hashing.
        
        Returns:
            str: SHA256 hash as hexadecimal string
        """
        #sort keys for deterministic ordering
        transaction_json = json.dumps(self.to_dict(), sort_keys=True)
        return hashlib.sha256(transaction_json.encode('utf-8')).hexdigest()
    
    
    def sign(self, private_key_str, password=None):
        """
        Sign transaction with sender's private key.
        
        Args:
            private_key_str: Sender's private key as PEM string
            password: Password if key is encrypted (optional)
        
        Returns:
            bool: True if signing successful
        """
        #prevent signing mining rewards
        if self.from_address is None:
            return False
        
        try:
            #get string that needs to be signed
            message = self.to_string_for_signing()
            
            #sign it using wallet.py's sign_transaction function
            self.signature = sign_transaction(message, private_key_str, password=password)
            return True
        except Exception as e:
            return False
    
    
    def is_valid(self):
        """
        Core security method - validates transaction legitimacy.
        
        Checks:
        A) Mining reward case (no signature needed)
        B) Address format validation
        C) Amount validation (must be > 0)
        D) Signature exists
        E) Public key matches address
        F) Signature verification
        
        Returns:
            bool: True if all checks pass
        """
        
        #===== A) MINING REWARD CHECK =====
        #mining rewards have from_address = None (no sender)
        if self.from_address is None:
            return self.amount > 0
        
        
        #===== B) ADDRESS FORMAT VALIDATION =====
        #both addresses must exist and start with "CC"
        if not self.from_address or not self.to_address:
            return False
        
        if not self.from_address.startswith("CC") or not self.to_address.startswith("CC"):
            return False
        
        if self.from_address == self.to_address:
            return False
        
        
        #===== C) AMOUNT VALIDATION =====
        #amount must be positive
        if self.amount <= 0:
            return False
        
        
        #===== D) SIGNATURE AND PUBLIC KEY EXIST =====
        if not self.signature or not self.public_key:
            return False
        
        
        #===== E) PUBLIC KEY MATCHES ADDRESS =====
        #verify public key corresponds to sender address
        derived_address = get_address_from_public_key(self.public_key)
        if derived_address != self.from_address:
            return False
        
        
        #===== F) SIGNATURE VERIFICATION =====
        #use wallet.py to verify ECDSA signature
        message = self.to_string_for_signing()
        is_signed = verify_signature(message, self.signature, self.public_key)
        
        if not is_signed:
            return False
        
        
        #✅ ALL CHECKS PASSED
        return True
    
    
    def to_dict(self):
        """
        Convert transaction to dictionary.
        
        Used for:
        - API responses
        - Database storage
        - Blockchain storage
        
        Returns:
            dict: Transaction data
        """
        return {
            "from_address": self.from_address,
            "to_address": self.to_address,
            "amount": self.amount,
            "nonce": self.nonce,
            "timestamp": self.timestamp,
            "signature": self.signature,
            "public_key": self.public_key
        }
    
    
    @staticmethod
    def from_dict(data):
        """
        Creates Transaction object from dictionary.
        
        Used for:
        - Loading from database
        - Receiving from API
        - Rebuilding transactions in blockchain
        
        Args:
            data: Dictionary with transaction fields
        
        Returns:
            Transaction: Reconstructed transaction
        """
        tx = Transaction(
            from_address=data.get("from_address"),
            to_address=data.get("to_address"),
            amount=data.get("amount"),
            nonce=data.get("nonce")
        )
        tx.timestamp = data.get("timestamp", time.time())
        tx.signature = data.get("signature")
        tx.public_key = data.get("public_key")
        return tx
    
    
    def __repr__(self):
        """String representation for debugging."""
        return f"Transaction({self.from_address} -> {self.to_address}: {self.amount} CC)"


#===== TESTING =====
if __name__ == "__main__":
    from app.blockchain.wallet import generate_keypair
    
    print("=" * 60)
    print("🧪 TRANSACTION VALIDATION TEST")
    print("=" * 60)
    
    #generate two wallets
    alice_private, alice_public = generate_keypair(password="alice_pass")
    bob_private, bob_public = generate_keypair(password="bob_pass")
    
    alice_address = get_address_from_public_key(alice_public)
    bob_address = get_address_from_public_key(bob_public)
    
    print(f"\nAlice's address: {alice_address}")
    print(f"Bob's address: {bob_address}")
    
    
    #===== TEST 1: Valid Transaction =====
    print("\n" + "=" * 60)
    print("✅ TEST 1: Valid Transaction")
    print("=" * 60)
    
    tx1 = Transaction(alice_address, bob_address, 10.5, nonce=0)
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
    
    
    #===== TEST 2: Tampered Amount =====
    print("\n" + "=" * 60)
    print("❌ TEST 2: Tampered Amount")
    print("=" * 60)
    
    tx2 = Transaction(alice_address, bob_address, 10.5, nonce=1)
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
    
    
    #===== TEST 3: Wrong Public Key =====
    print("\n" + "=" * 60)
    print("❌ TEST 3: Wrong Public Key")
    print("=" * 60)
    
    tx3 = Transaction(alice_address, bob_address, 5.0, nonce=2)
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
    
    
    #===== TEST 4: Mining Reward =====
    print("\n" + "=" * 60)
    print("✅ TEST 4: Mining Reward (no signature needed)")
    print("=" * 60)
    
    mining_reward = Transaction(None, bob_address, 50, nonce=0)
    print(f"Mining reward: {mining_reward}")
    print(f"Sender: None (mining reward)")
    print(f"No signature needed!")
    
    is_valid = mining_reward.is_valid()
    print(f"Valid? {is_valid}")
    if is_valid:
        print("✅ PASSED: Mining reward valid!\n")
    else:
        print("❌ FAILED: Mining reward should be valid!\n")
    
    
    #===== TEST 5: to_dict / from_dict =====
    print("\n" + "=" * 60)
    print("🔄 TEST 5: Serialization (to_dict / from_dict)")
    print("=" * 60)
    
    tx5 = Transaction(alice_address, bob_address, 7.5, nonce=5)
    tx5.sign(alice_private, password="alice_pass")
    tx5.public_key = alice_public
    
    tx_dict = tx5.to_dict()
    print(f"Converted to dict ✓")
    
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