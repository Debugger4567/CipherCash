"""
block_repository.py - Blockchain data access layer (CORRECTED)

NOTE: Transaction hashes are now calculated in Transaction class!
Repository only stores what's provided.
"""

import json
import logging
import hashlib
from app.database.database import execute_transaction, execute_query_dict, execute_query_scalar

logger = logging.getLogger(__name__)


# ===== BLOCK PERSISTENCE (ATOMIC) =====

def save_block_with_transactions(block_dict):
    """
    Atomically save block and all its transactions.
    
    ✅ Now uses tx_hash from transaction dict (not calculated here)
    """
    try:
        queries = []
        
        # ===== INSERT BLOCK =====
        block_query = """
        INSERT INTO blocks 
        (block_index, timestamp, previous_hash, nonce, hash, transactions_json)
        VALUES (%s, %s, %s, %s, %s, %s)
        """
        
        block_params = (
            block_dict["index"],
            block_dict["timestamp"],
            block_dict["previous_hash"],
            block_dict["nonce"],
            block_dict["hash"],
            json.dumps(block_dict["transactions"])
        )
        
        queries.append((block_query, block_params))
        
        # ===== INSERT TRANSACTIONS =====
        tx_query = """
        INSERT INTO transactions
        (from_address, to_address, amount, nonce, timestamp, signature, public_key, block_index, tx_hash)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        
        for tx in block_dict["transactions"]:
            # ✅ Use tx_hash from transaction dict (already calculated)
            tx_hash = tx.get("tx_hash")
            
            if not tx_hash:
                logger.warning(f"⚠️  Transaction missing tx_hash: {tx}")
                tx_hash = _calculate_tx_hash_fallback(tx)
            
            tx_params = (
                tx.get("from_address"),
                tx.get("to_address"),
                tx.get("amount"),
                tx.get("nonce", 0),
                tx.get("timestamp"),
                tx.get("signature"),
                tx.get("public_key"),
                block_dict["index"],
                tx_hash
            )
            
            queries.append((tx_query, tx_params))
        
        # ===== EXECUTE ATOMICALLY =====
        success = execute_transaction(queries)
        
        if success:
            logger.info(f"✅ Block #{block_dict['index']} + {len(block_dict['transactions'])} transactions saved atomically")
            return True
        else:
            logger.error(f"❌ Failed to save block #{block_dict['index']}")
            return False
    
    except Exception as e:
        logger.error(f"❌ Block persistence error: {e}")
        return False


def load_blocks_from_db():
    """
    Load all blocks from database in order.
    ✅ Uses correct column name: transactions_json
    ✅ Handles JSONB safely
    """
    try:
        query = """
        SELECT 
            block_index as "index",
            timestamp,
            previous_hash,
            nonce,
            hash,
            transactions_json as transactions
        FROM blocks
        ORDER BY block_index ASC
        """
        
        results = execute_query_dict(query)
        
        if not results:
            logger.info("ℹ️  No blocks found in database (fresh start)")
            return []
        
        # Convert JSON strings back to lists (handle both JSONB and string)
        for block in results:
            try:
                # ✅ ISSUE 2 FIX: Check if already decoded
                if isinstance(block['transactions'], str):
                    block['transactions'] = json.loads(block['transactions'])
                # If it's already a dict/list, psycopg2 already decoded it
                elif not isinstance(block['transactions'], (list, dict)):
                    logger.error(f"❌ Unexpected transactions type: {type(block['transactions'])}")
                    return []
            except json.JSONDecodeError as e:
                logger.error(f"❌ Corrupted JSON in block #{block['index']}: {e}")
                return []
        
        logger.info(f"✅ Loaded {len(results)} blocks from database")
        return results
    
    except Exception as e:
        logger.error(f"❌ Failed to load blocks: {e}")
        return []


def get_wallet_balance(address):
    """
    Calculate wallet balance from confirmed transactions.
    """
    try:
        query = """
        SELECT 
            COALESCE(SUM(CASE WHEN to_address = %s THEN amount ELSE 0 END), 0) -
            COALESCE(SUM(CASE WHEN from_address = %s THEN amount ELSE 0 END), 0) as balance
        FROM transactions
        """
        
        result = execute_query_scalar(query, params=(address, address))
        balance = float(result['balance']) if result else 0.0
        
        logger.debug(f"Balance for {address[:12]}...: {balance} CC")
        return balance
    
    except Exception as e:
        logger.error(f"❌ Failed to get balance: {e}")
        return 0.0


def get_transaction_count(address):
    """
    Get number of confirmed outgoing transactions (next nonce).
    """
    try:
        query = """
        SELECT COUNT(*) as count
        FROM transactions
        WHERE from_address = %s
        """
        
        result = execute_query_scalar(query, params=(address,))
        count = int(result['count']) if result else 0
        
        logger.debug(f"Transaction count for {address[:12]}...: {count}")
        return count
    
    except Exception as e:
        logger.error(f"❌ Failed to get transaction count: {e}")
        return 0


def get_wallet_transactions(address, limit=100):
    """
    Get transaction history for a wallet.
    """
    try:
        query = """
        SELECT 
            from_address,
            to_address,
            amount,
            nonce,
            timestamp,
            block_index,
            tx_hash
        FROM transactions
        WHERE from_address = %s OR to_address = %s
        ORDER BY timestamp DESC
        LIMIT %s
        """
        
        results = execute_query_dict(query, params=(address, address, limit))
        logger.info(f"✅ Loaded {len(results)} transactions for {address[:12]}...")
        return results
    
    except Exception as e:
        logger.error(f"❌ Failed to get wallet transactions: {e}")
        return []


def get_blockchain_stats():
    """
    Get statistics about the blockchain.
    """
    try:
        block_result = execute_query_scalar("SELECT COUNT(*) as count FROM blocks")
        tx_result = execute_query_scalar("SELECT COUNT(*) as count FROM transactions")
        volume_result = execute_query_scalar("SELECT COALESCE(SUM(amount), 0) as total FROM transactions")
        
        return {
            'total_blocks': int(block_result['count']) if block_result else 0,
            'total_transactions': int(tx_result['count']) if tx_result else 0,
            'total_volume': float(volume_result['total']) if volume_result else 0.0
        }
    
    except Exception as e:
        logger.error(f"❌ Failed to get stats: {e}")
        return {'total_blocks': 0, 'total_transactions': 0, 'total_volume': 0.0}


def verify_database_integrity():
    """
    Quick check that database structure is valid.
    """
    try:
        block_count = execute_query_scalar("SELECT COUNT(*) as count FROM blocks")
        tx_count = execute_query_scalar("SELECT COUNT(*) as count FROM transactions")
        
        if block_count is None or tx_count is None:
            return False, "❌ Database tables not initialized"
        
        return True, f"✅ Database valid ({block_count['count']} blocks, {tx_count['count']} transactions)"
    
    except Exception as e:
        return False, f"❌ Database integrity check failed: {e}"


def clear_blockchain_data():
    """
    ⚠️  DANGEROUS - Clear all blockchain data from database.
    """
    try:
        from app.database.database import execute_query
        
        execute_query("DELETE FROM transactions")
        execute_query("DELETE FROM blocks")
        
        logger.warning("⚠️  All blockchain data cleared from database!")
        return True
    
    except Exception as e:
        logger.error(f"❌ Failed to clear blockchain data: {e}")
        return False


# ===== HELPER (FALLBACK ONLY) =====

def _calculate_tx_hash_fallback(tx_dict):
    """
    FALLBACK: Calculate transaction hash only if not in dict.
    
    This should rarely happen - transactions should always include tx_hash!
    """
    logger.warning("⚠️  Calculating tx_hash in repository (should be in Transaction class)")
    tx_json = json.dumps(tx_dict, sort_keys=True)
    return hashlib.sha256(tx_json.encode('utf-8')).hexdigest()