'''
wallet.py -Cryptographic wallet functionality for CiperCash

Handles: 
- Keypair generation(public + private keys)
- Transaction signing
- Signature verification
- Key serialization/deserialization
- Address generatio
'''

from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.exceptions import InvalidSignature
import base64
import hashlib


def generate_keypair(password=None):
    """
    Creates a new public/private key pair using SECP256K1 (same as Bitcoin).
    
    Args:
        password: Optional password to encrypt the private key (RECOMMENDED!)
    
    Returns:
        tuple: (private_key_string, public_key_string)
    
    Example:
        # Encrypted (secure):
        private_key, public_key = generate_keypair(password="MySecurePass123")
        
        # Unencrypted (development only):
        private_key, public_key = generate_keypair()
    """

    #generate a private key using SECP256K1 curve
    private_key = ec.generate_private_key(ec.SECP256K1())

    #derive the public from from the private key(mathematical relationship)
    public_key = private_key.public_key()

    #convert to storable strings (with optional encryption)
    private_key_str = serialize_private_key(private_key, password=password)
    public_key_str = serialize_public_key(public_key)

    return private_key_str, public_key_str


def serialize_private_key(private_key, password=None):
    """
    Convert private key object to PEM format string.
    
    Args:
        private_key: Private key object from cryptography library
        password: Optional password to encrypt the key (recommended!)
        
    Returns:
        str: PEM encoded private key string (encrypted if password provided)
    """
    #choose encryption algorithm based on password
    if password:
        encryption_algo = serialization.BestAvailableEncryption(password.encode('utf-8'))
    else:
        encryption_algo = serialization.NoEncryption()

    pem = private_key.private_bytes(
          encoding = serialization.Encoding.PEM,
          format = serialization.PrivateFormat.PKCS8,
            encryption_algorithm = encryption_algo

    )
    return pem.decode('utf-8')

def serialize_public_key(public_key):
    """
    Convert public key object to PEM format string.
    
    Args:
        public_key: Public key object from cryptography library
        
    Returns:
        str: PEM encoded public key string
    """
    pem = public_key.public_bytes(
        encoding = serialization.Encoding.PEM,
        format = serialization.PublicFormat.SubjectPublicKeyInfo
        )
    return pem.decode('utf-8')

def deserialize_private_key(pem_str, password=None):
    """
    Convert PEM string back to private key object.
    
    Args:
        private_key_str: PEM encoded private key string
        password: Password if key is encrypted (None if unencrypted)
        
    Returns:
        Private key object
        
    Raises:
        ValueError: If password is incorrect or missing when needed
    """
    password_bytes = password.encode('utf-8') if password else None

    return serialization.load_pem_private_key(pem_str.encode('utf-8'), 
                                              password=password_bytes)

def deserialize_public_key(public_key_str):
    """
    Convert PEM string back to public key object.
    
    Args:
        public_key_str: PEM encoded public key string
        
    Returns:
        Public key object
    """
    return serialization.load_pem_public_key(public_key_str.encode('utf-8'))



def sign_transaction(transaction_data, private_key_str, password=None):
    """
    Sign transaction data with private key.
    This proves you authorized the transaction.
    
    Args:
        transaction_data: String representation of transaction (usually JSON)
        private_key_str: Private key as PEM string
        password: Password if private key is encrypted (None if unencrypted)
        
    Returns:
        str: Base64 encoded signature
        
    Example:
        tx_data = '{"from":"Matt","to":"Clint","amount":10}'
        signature = sign_transaction(tx_data, my_private_key, password="MyPass")
    """
    #load the private key from string(with password if encrypted)
    private_key = deserialize_private_key(private_key_str, password=password)   

    #convert transaction to bytes
    message= transaction_data.encode('utf-8')

    #sign the message using ECDSA with SHA256
    signature = private_key.sign(message, ec.ECDSA(hashes.SHA256()))

    #convert signature to base64 string for easy transport
    return base64.b64encode(signature).decode('utf-8')

def verify_signature(transaction_data, signature_str, public_key_str):
    """
    Verify that signature is valid for this transaction and public key.
    Server uses this to validate transactions.
    
    Args:
        transaction_data: String representation of transaction
        signature_str: Base64 encoded signature
        public_key_str: Public key as PEM string
        
    Returns:
        bool: True if signature is valid, False otherwise
        
    Example:
        is_valid = verify_signature(tx_data, signature, sender_public_key)
        if is_valid:
            print("Transaction is authentic!")
    """

    try:
        #load public key
        public_key = deserialize_public_key(public_key_str)

        #decode signature from base64
        signature = base64.b64decode(signature_str)
        message = transaction_data.encode('utf-8')

        #verify the signature
        public_key.verify(signature, message, ec.ECDSA(hashes.SHA256()))

        #if no excpetion thrown, signature is valid

        return True
    
    except InvalidSignature:
        #signature dosen't match
        return False
    except Exception:
        #something else went wrong(bad key format, etc.)
        #don't print - could leak sensitive info in production
        return False
    

def get_address_from_public_key(public_key_str):
    """
    Generate a short wallet address from public key.
    This is what users see (like CC_7A3F9B2E1D8C4A6F5E1B2C3D4E5F6789).
    
    Args:
        public_key_str: Public key as PEM string
        
    Returns:
        str: Short wallet address with CC_ prefix
        
    Example:
        address = get_address_from_public_key(public_key)
        print(f"Your wallet: {address}")  # CC_7A3F9B2E1D8C4A6F5E1B2C3D4E5F6789
    
    Note:
        This is a simplified version. Production blockchains like Bitcoin use:
        - SHA256 + RIPEMD160 double hashing
        - Checksum for error detection
        - Base58 encoding
        For CipherCash, this simpler approach is sufficient.
    """

    #hash the public key to create shorter representation
    hash_obj = hashlib.sha256(public_key_str.encode('utf-8'))

    #take first 40 characters of hex hash for better uniqueness
    address = hash_obj.hexdigest()[:40].upper()

    #add CipherCash "CC_" prefix (with underscore for consistency)
    return f"CC_{address}"

#example usage/testing

if __name__ ==  "__main__":
    print("=== CipherCash Wallet Test ===\n")

    #Test 1: unencrypted keypair (development mode)
    print("Test 1: Unencrypted Keys (Development)")
    print ("-" * 50)
    private_key, public_key = generate_keypair()
    print(f"Private key(unencrypted):\n{private_key[:50]}...\n")
    address = get_address_from_public_key(public_key)
    print(f"Wallet address: {address}\n")

    #sign and verify
    transaction = '{"from":"Matt", "to":"Clint", "amount":10}'
    signature = sign_transaction(transaction, private_key)
    is_valid = verify_signature(transaction, signature, public_key)
    print(f"Signature valid: {is_valid}\n")

    # Test 2: password-encrypted keypair (SECURE!)
    print("\nTEST 2: Password-Encrypted Keys (Secure)")
    print("-" * 50)
    password = "MySecurePassword123!"
    enc_private_key, enc_public_key = generate_keypair(password=password)
    print(f"Private key (encrypted):\n{enc_private_key[:50]}...\n")
    enc_address = get_address_from_public_key(enc_public_key)
    print(f"Wallet address: {enc_address}\n")

    # Sign with encrypted key (requires password)
    enc_signature = sign_transaction(transaction, enc_private_key, password=password)
    enc_is_valid = verify_signature(transaction, enc_signature, enc_public_key)
    print(f"Signature valid: {enc_is_valid}\n")


    # Test 3: try to use encrypted key WITHOUT password (should fail)
    print("\nTEST 3: Wrong Password / No Password")
    print("-" * 50)
    try:
        bad_signature = sign_transaction(transaction, enc_private_key, password=None)
        print("❌ ERROR: Should have failed without password!")
    except Exception as e:
        print(f"✅ Correctly rejected: {type(e).__name__}\n")
    
    try:
        bad_signature = sign_transaction(transaction, enc_private_key, password="WrongPassword")
        print("❌ ERROR: Should have failed with wrong password!")
    except Exception as e:
        print(f"✅ Correctly rejected: {type(e).__name__}\n")

    # Test 4: tampered transaction detection
    print("\nTest 4: Tampered Transaction Detection")
    print("-" * 50)
    fake_transaction = '{"from":"Matt", "to":"Clint", "amount":1000}'  
    is_valid_fake = verify_signature(fake_transaction, signature, public_key)
    print(f"Tampered signature valid: {is_valid_fake}")

    print("\n" + "=" * 50)
    print("All Tests Completed!🤠")
    print("=" * 50)