"""
Transaction service - business logic for transaction operations.

Handles:
- Transaction creation and signing
- Balance queries
- Transaction validation
- Transaction history formatting
"""

import logging
from typing import Tuple, Optional, List
from time import time
from decimal import Decimal

from app.blockchain.transaction import Transaction
from app.models.user import User
from app.utils.validators import validate_address, validate_amount
from app.repositories import user_repository

logger = logging.getLogger(__name__)


def create_and_sign_transaction(
    user: User,
    to_address: str,
    amount: float,
    password: str,
    blockchain
) -> Tuple[bool, str, Optional[dict]]:
    """
    Create, sign, and submit transaction to blockchain.
    
    Steps:
    1. Validate recipient address
    2. Validate transaction amount
    3. Verify user password
    4. Get next nonce from blockchain
    5. Create transaction object
    6. Sign transaction with user's private key
    7. Submit to blockchain mempool
    
    Args:
        user: User object (sender)
        to_address: Recipient wallet address
        amount: Amount to send
        password: User password (to decrypt private key)
        blockchain: Blockchain instance
    
    Returns:
        tuple: (success: bool, message: str, data: dict or None)
        data contains: tx_hash, new_balance, mempool_size
    """
    try:
        # ===== STEP 1: VALIDATE RECIPIENT ADDRESS =====
        valid, msg = validate_address(to_address)
        if not valid:
            return False, f"Invalid recipient address: {msg}", None
        
        # Check not sending to self
        if to_address == user.address:
            return False, "Cannot send coins to yourself", None
        
        # ===== STEP 2: VALIDATE AMOUNT =====
        valid, msg = validate_amount(amount)
        if not valid:
            return False, f"Invalid amount: {msg}", None
        
        # ===== STEP 3: VERIFY PASSWORD =====
        import bcrypt
        try:
            password_valid = bcrypt.checkpw(password.encode('utf-8'), user.password_hash.encode('utf-8'))
            if not password_valid:
                logger.warning(f"⚠️  Invalid password for transaction from {user.address[:20]}...")
                return False, "Invalid password", None
        except Exception as e:
            logger.error(f"❌ Password verification failed: {e}")
            return False, "Password verification failed", None
        
        # ===== STEP 4: GET NEXT NONCE =====
        try:
            nonce = blockchain.get_transaction_count(user.address)
            logger.debug(f"📊 Next nonce for {user.address[:20]}...: {nonce}")
        except Exception as e:
            logger.error(f"❌ Failed to get nonce: {e}")
            return False, "Failed to get transaction nonce", None
        
        # ===== STEP 5: CREATE TRANSACTION =====
        try:
            tx = Transaction(
                from_address=user.address,
                to_address=to_address,
                amount=amount,
                nonce=nonce
            )
            tx.timestamp = time()
            logger.debug(f"📝 Transaction created: {amount} CC from {user.address[:20]}... to {to_address[:20]}...")
        except Exception as e:
            logger.error(f"❌ Transaction creation failed: {e}")
            return False, f"Failed to create transaction: {str(e)}", None
        
        # ===== STEP 6: SIGN TRANSACTION =====
        try:
            # Sign using user's encrypted private key
            tx.sign(user.encrypted_private_key, password=password)
            tx.public_key = user.public_key
            logger.debug(f"✍️  Transaction signed")
        except Exception as e:
            logger.error(f"❌ Transaction signing failed: {e}")
            return False, f"Failed to sign transaction: {str(e)}", None
        
        # ===== STEP 7: SUBMIT TO BLOCKCHAIN =====
        try:
            success, result = blockchain.add_transaction(tx.to_dict())
            
            if not success:
                # result is an error dict
                error_msg = result.get("message", str(result)) if isinstance(result, dict) else str(result)
                logger.warning(f"⚠️  Transaction rejected: {error_msg}")
                return False, error_msg, None
            
            # Calculate transaction hash
            tx_hash = tx.calculate_hash()
            
            # Get new balance
            new_balance = float(blockchain.get_balance(user.address))
            
            logger.info(f"✅ Transaction submitted: {tx_hash[:16]}... ({amount} CC)")
            
            return True, "Transaction submitted successfully", {
                "tx_hash": tx_hash,
                "from_address": user.address,
                "to_address": to_address,
                "amount": amount,
                "nonce": nonce,
                "timestamp": tx.timestamp,
                "new_balance": new_balance,
                "mempool_size": len(blockchain.pending_transactions)
            }
        
        except Exception as e:
            logger.error(f"❌ Failed to submit transaction: {e}")
            return False, f"Failed to submit transaction: {str(e)}", None
    
    except Exception as e:
        logger.error(f"❌ Transaction service error: {e}")
        return False, f"Transaction failed: {str(e)}", None


def get_balance_info(address: str, blockchain) -> dict:
    """
    Get comprehensive balance information for an address.
    
    Args:
        address: Wallet address
        blockchain: Blockchain instance
    
    Returns:
        dict: Balance information including confirmed, pending, next nonce
    """
    try:
        # Get confirmed balance
        confirmed_balance = float(blockchain.get_balance(address))
        
        # Get pending balance (includes pending transactions)
        pending_balance = float(blockchain._get_balance_up_to_pending(address))
        
        # Get transaction count (for nonce)
        transaction_count = blockchain.get_transaction_count(address)
        
        # Calculate next nonce (confirmed + pending)
        pending_count = sum(1 for tx in blockchain.pending_transactions if tx['from_address'] == address)
        next_nonce = transaction_count + pending_count
        
        return {
            "address": address,
            "confirmed_balance": confirmed_balance,
            "pending_balance": pending_balance,
            "total_balance": pending_balance,  # Total includes pending
            "next_nonce": next_nonce,
            "transaction_count": transaction_count,
            "pending_transactions": pending_count
        }
    
    except Exception as e:
        logger.error(f"❌ Failed to get balance info: {e}")
        return {
            "address": address,
            "confirmed_balance": 0.0,
            "pending_balance": 0.0,
            "total_balance": 0.0,
            "next_nonce": 0,
            "transaction_count": 0,
            "pending_transactions": 0,
            "error": str(e)
        }


def get_transaction_history(address: str, blockchain, limit: int = 50) -> List[dict]:
    """
    Get transaction history for an address.
    
    Args:
        address: Wallet address
        blockchain: Blockchain instance
        limit: Maximum number of transactions to return
    
    Returns:
        list: List of transaction dictionaries with status
    """
    try:
        transactions = []
        current_block_height = len(blockchain.chain)
        
        # ===== CONFIRMED TRANSACTIONS (from blockchain) =====
        for block_idx, block in enumerate(blockchain.chain):
            for tx in block['transactions']:
                # Check if transaction involves this address
                if tx['from_address'] == address or tx['to_address'] == address:
                    
                    # Determine transaction type
                    if tx['from_address'] == address:
                        tx_type = "sent"
                    elif tx['to_address'] == address:
                        tx_type = "received"
                    else:
                        tx_type = "unknown"
                    
                    # Calculate confirmations
                    confirmations = current_block_height - block_idx
                    
                    transactions.append({
                        "tx_hash": tx.get('tx_hash', 'unknown'),
                        "from_address": tx['from_address'],
                        "to_address": tx['to_address'],
                        "amount": tx['amount'],
                        "nonce": tx.get('nonce', 0),
                        "timestamp": tx['timestamp'],
                        "block_index": block_idx,
                        "block_hash": block['hash'][:16] + "...",
                        "confirmations": confirmations,
                        "status": "confirmed",
                        "type": tx_type
                    })
        
        # ===== PENDING TRANSACTIONS (from mempool) =====
        for tx in blockchain.pending_transactions:
            if tx['from_address'] == address or tx['to_address'] == address:
                
                # Determine transaction type
                if tx['from_address'] == address:
                    tx_type = "sent"
                elif tx['to_address'] == address:
                    tx_type = "received"
                else:
                    tx_type = "unknown"
                
                # Calculate age
                age_seconds = time() - tx['timestamp']
                
                transactions.append({
                    "tx_hash": tx.get('tx_hash', 'pending'),
                    "from_address": tx['from_address'],
                    "to_address": tx['to_address'],
                    "amount": tx['amount'],
                    "nonce": tx.get('nonce', 0),
                    "timestamp": tx['timestamp'],
                    "block_index": None,
                    "block_hash": None,
                    "confirmations": 0,
                    "status": "pending",
                    "type": tx_type,
                    "age_seconds": age_seconds
                })
        
        # Sort by timestamp (newest first)
        transactions.sort(key=lambda x: x['timestamp'], reverse=True)
        
        # Apply limit
        if limit:
            transactions = transactions[:limit]
        
        logger.debug(f"📊 Found {len(transactions)} transactions for {address[:20]}...")
        
        return transactions
    
    except Exception as e:
        logger.error(f"❌ Failed to get transaction history: {e}")
        return []


def get_transaction_by_hash(tx_hash: str, blockchain) -> Optional[dict]:
    """
    Find transaction by hash in blockchain or mempool.
    
    Args:
        tx_hash: Transaction hash
        blockchain: Blockchain instance
    
    Returns:
        dict: Transaction details or None if not found
    """
    try:
        current_block_height = len(blockchain.chain)
        
        # ===== SEARCH BLOCKCHAIN =====
        for block_idx, block in enumerate(blockchain.chain):
            for tx in block['transactions']:
                if tx.get('tx_hash') == tx_hash:
                    confirmations = current_block_height - block_idx
                    
                    return {
                        "tx_hash": tx_hash,
                        "from_address": tx['from_address'],
                        "to_address": tx['to_address'],
                        "amount": tx['amount'],
                        "nonce": tx.get('nonce', 0),
                        "timestamp": tx['timestamp'],
                        "signature": tx.get('signature'),
                        "public_key": tx.get('public_key'),
                        "block_index": block_idx,
                        "block_hash": block['hash'],
                        "confirmations": confirmations,
                        "status": "confirmed"
                    }
        
        # ===== SEARCH MEMPOOL =====
        for tx in blockchain.pending_transactions:
            if tx.get('tx_hash') == tx_hash:
                age_seconds = time() - tx['timestamp']
                
                return {
                    "tx_hash": tx_hash,
                    "from_address": tx['from_address'],
                    "to_address": tx['to_address'],
                    "amount": tx['amount'],
                    "nonce": tx.get('nonce', 0),
                    "timestamp": tx['timestamp'],
                    "signature": tx.get('signature'),
                    "public_key": tx.get('public_key'),
                    "block_index": None,
                    "block_hash": None,
                    "confirmations": 0,
                    "status": "pending",
                    "age_seconds": age_seconds
                }
        
        # Not found
        return None
    
    except Exception as e:
        logger.error(f"❌ Failed to find transaction: {e}")
        return None
