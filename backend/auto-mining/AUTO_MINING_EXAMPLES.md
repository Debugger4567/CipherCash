# CipherCash Auto-Mining: Practical Examples

## Quick Start

### **Example 1: Basic Auto-Mining (Default)**

```python
from app.blockchain.blockchain import Blockchain
from app.blockchain.transaction import Transaction
from app.blockchain.wallet import generate_keypair, get_address_from_public_key

# Create blockchain with auto-mining enabled (default)
blockchain = Blockchain(difficulty=2, mining_reward=50, auto_mine=True)

# Create two wallets
alice_private, alice_public = generate_keypair(password="alice_pass")
alice_address = get_address_from_public_key(alice_public)

bob_private, bob_public = generate_keypair(password="bob_pass")
bob_address = get_address_from_public_key(bob_public)

# Alice creates a transaction
tx = Transaction(alice_address, bob_address, 10.0, nonce=0)
tx.sign(alice_private, password="alice_pass")
tx.public_key = alice_public

# Add transaction - this AUTOMATICALLY MINES it!
mined_block = blockchain.add_transaction(tx.to_dict())

if mined_block:
    print(f"✅ Transaction mined in Block #{mined_block['index']}")
    print(f"   Block hash: {mined_block['hash']}")
    print(f"   Transactions in block: {len(mined_block['transactions'])}")
else:
    print("❌ Mining did not occur")

# Check balances
print(f"\nBalances:")
print(f"  Alice: {blockchain.get_balance(alice_address)} CC")
print(f"  Bob: {blockchain.get_balance(bob_address)} CC")
print(f"  System: {blockchain.get_balance('CC_SYSTEM_MINER_AUTO')} CC")

# Output:
# ✅ Transaction mined in Block #1
#    Block hash: 00f4c2b8e9a1d3f6...
#    Transactions in block: 2
# 
# Balances:
#   Alice: -10 CC
#   Bob: 10 CC
#   System: 50 CC
```

---

## Example 2: Batch Processing (Manual Mining, auto_mine=False)

```python
from app.blockchain.blockchain import Blockchain
from app.blockchain.transaction import Transaction
from app.blockchain.wallet import generate_keypair, get_address_from_public_key

# Create blockchain WITHOUT auto-mining
blockchain = Blockchain(difficulty=2, mining_reward=50, auto_mine=False)

# Generate wallets for 3 users
wallets = {}
for name in ['Alice', 'Bob', 'Charlie']:
    priv, pub = generate_keypair(password=f"{name.lower()}_pass")
    wallets[name] = {
        'private': priv,
        'public': pub,
        'address': get_address_from_public_key(pub)
    }

# All three create transactions
transactions = [
    ('Alice', 'Bob', 10.0),
    ('Bob', 'Charlie', 5.0),
    ('Charlie', 'Alice', 7.5),
]

print("Adding transactions without mining...")
for i, (from_user, to_user, amount) in enumerate(transactions):
    from_addr = wallets[from_user]['address']
    to_addr = wallets[to_user]['address']
    
    tx = Transaction(from_addr, to_addr, amount, nonce=i)
    tx.sign(wallets[from_user]['private'], 
            password=f"{from_user.lower()}_pass")
    tx.public_key = wallets[from_user]['public']
    
    # Add to mempool (NO mining happens)
    result = blockchain.add_transaction(tx.to_dict())
    print(f"  {from_user} → {to_user}: {amount} CC (queued)")

print(f"\nPending transactions in mempool: {len(blockchain.pending_transactions)}")

# Now mine all three at once!
print(f"\nMining all pending transactions...")
mined_block = blockchain.manual_mine()

print(f"✅ All transactions mined together!")
print(f"   Block #{mined_block['index']}")
print(f"   Contains {len(mined_block['transactions'])} total entries:")
for tx in mined_block['transactions'][:-1]:  # Exclude mining reward
    print(f"     - {tx['from_address'][:8]}...→{tx['to_address'][:8]}...: {tx['amount']} CC")
print(f"     - Mining Reward (System → System): {mined_block['transactions'][-1]['amount']} CC")

# Final balances
print(f"\nFinal Balances:")
for name in ['Alice', 'Bob', 'Charlie']:
    balance = blockchain.get_balance(wallets[name]['address'])
    print(f"  {name}: {balance} CC")

# Output:
# Adding transactions without mining...
#   Alice → Bob: 10.0 CC (queued)
#   Bob → Charlie: 5.0 CC (queued)
#   Charlie → Alice: 7.5 CC (queued)
#
# Pending transactions in mempool: 3
#
# Mining all pending transactions...
# ✅ All transactions mined together!
#    Block #1
#    Contains 4 total entries:
#      - CCa3f9...→CCb5f2...: 10.0 CC
#      - CCb5f2...→CCc8d1...: 5.0 CC
#      - CCc8d1...→CCa3f9...: 7.5 CC
#      - Mining Reward (System → System): 50 CC
#
# Final Balances:
#   Alice: 47.5 CC
#   Bob: 45.0 CC
#   Charlie: 47.5 CC
```

---

## Example 3: Custom Miner Address

```python
# Scenario: Want to mine with a specific address (not SYSTEM_MINER)
blockchain = Blockchain(difficulty=2, mining_reward=50, auto_mine=False)

alice_address = "CC_ALICE"
bob_address = "CC_BOB"
miner_address = "CC_CUSTOM_MINER"

# Create transaction
tx_dict = {
    "from_address": alice_address,
    "to_address": bob_address,
    "amount": 10.0,
    "nonce": 0,
    "timestamp": 1234567890.0,
    "signature": "fake_sig_for_example",
    "public_key": "fake_key_for_example"
}

blockchain.add_transaction(tx_dict)

# Mine with custom miner address
block = blockchain.manual_mine(miner_address=miner_address)

# Check mining reward went to custom miner
mining_reward_tx = block['transactions'][-1]
print(f"Mining reward to: {mining_reward_tx['to_address']}")
assert mining_reward_tx['to_address'] == miner_address
print(f"✅ Custom miner received reward!")

# Output:
# Mining reward to: CC_CUSTOM_MINER
# ✅ Custom miner received reward!
```

---

## Example 4: Real-World Scenario - Store Accepting Payments

```python
"""
Scenario: An online store processes customer payments
- Each purchase creates a transaction
- Transactions are automatically mined
- Store owner can check balance anytime
"""

from app.blockchain.blockchain import Blockchain
from app.blockchain.transaction import Transaction
from app.blockchain.wallet import generate_keypair, get_address_from_public_key

# Initialize blockchain with auto-mining
blockchain = Blockchain(difficulty=2, mining_reward=50, auto_mine=True)

# Store setup
store_private, store_public = generate_keypair(password="store_pass")
store_address = get_address_from_public_key(store_public)

# Customer purchases
customers = [
    ('alice', 99.99),
    ('bob', 49.50),
    ('charlie', 150.00),
]

blocks_created = []

for customer_name, purchase_amount in customers:
    print(f"\n{customer_name.capitalize()} makes a purchase for {purchase_amount} CC")
    
    # Create customer wallet (simplified - in real life verify customer)
    cust_private, cust_public = generate_keypair(password=f"{customer_name}_pass")
    cust_address = get_address_from_public_key(cust_public)
    
    # Create payment transaction
    tx = Transaction(cust_address, store_address, purchase_amount, 
                    nonce=blockchain.get_transaction_count(cust_address))
    tx.sign(cust_private, password=f"{customer_name}_pass")
    tx.public_key = cust_public
    
    # Add transaction (AUTOMATICALLY MINED!)
    block = blockchain.add_transaction(tx.to_dict())
    
    if block:
        blocks_created.append(block)
        print(f"  ✅ Payment processed and mined in Block #{block['index']}")
        print(f"     Hash: {block['hash'][:16]}...")
    
    # Show store balance
    store_balance = blockchain.get_balance(store_address)
    print(f"  Store balance: {store_balance} CC")

# Print transaction summary
print(f"\n{'='*50}")
print(f"TRANSACTION SUMMARY")
print(f"{'='*50}")
print(f"Total blocks created: {len(blocks_created)}")
print(f"Final store balance: {blockchain.get_balance(store_address)} CC")
print(f"Chain length: {len(blockchain.chain)}")

# Verify chain integrity
is_valid, error = blockchain.is_chain_valid()
print(f"Chain valid: {'✅ YES' if is_valid else '❌ NO'}")
if error:
    print(f"Error: {error}")

# Output:
# Alice makes a purchase for 99.99 CC
#   ✅ Payment processed and mined in Block #1
#      Hash: 00f4c2b8e9a1...
#   Store balance: 99.99 CC
#
# Bob makes a purchase for 49.50 CC
#   ✅ Payment processed and mined in Block #2
#      Hash: 00a8e3f1b2c...
#   Store balance: 149.49 CC
#
# Charlie makes a purchase for 150.00 CC
#   ✅ Payment processed and mined in Block #3
#      Hash: 00d7f6c9e2a...
#   Store balance: 299.49 CC
#
# ==================================================
# TRANSACTION SUMMARY
# ==================================================
# Total blocks created: 3
# Final store balance: 299.49 CC
# Chain length: 4 (1 genesis + 3 mined)
# Chain valid: ✅ YES
```

---

## Example 5: Handling Mining Delays

```python
"""
Scenario: What happens when mining takes a long time?
         (User waits for add_transaction to complete)
"""

from app.blockchain.blockchain import Blockchain
import time

# High difficulty = harder to mine = longer to wait
blockchain = Blockchain(difficulty=4, mining_reward=50, auto_mine=True)

print("Submitting transaction with difficulty=4...")
print("(Mining will take ~15 seconds on average)")

start_time = time.time()

# This will BLOCK while mining happens
tx_dict = {
    "from_address": "CC_ALICE",
    "to_address": "CC_BOB",
    "amount": 10.0,
    "nonce": 0,
    "timestamp": time.time(),
    "signature": "fake",
    "public_key": "fake"
}

block = blockchain.add_transaction(tx_dict)

elapsed = time.time() - start_time

print(f"✅ Mining completed in {elapsed:.2f} seconds")
print(f"   Block #{block['index']}")
print(f"   Hash: {block['hash']}")

# Output:
# Submitting transaction with difficulty=4...
# (Mining will take ~15 seconds on average)
# ✅ Mining completed in 14.32 seconds
#    Block #1
#    Hash: 0000f7b3c9e2a1d6...
```

---

## Example 6: Error Handling

```python
"""
Scenario: Handling edge cases and errors
"""

from app.blockchain.blockchain import Blockchain

blockchain = Blockchain(auto_mine=False)

print("Test 1: Try to mine with empty mempool")
try:
    block = blockchain.manual_mine()
except ValueError as e:
    print(f"❌ Caught error: {e}")

print("\nTest 2: Try to add invalid transaction (missing fields)")
invalid_tx = {"from_address": "CC_ALICE"}  # Missing many fields!
result = blockchain.add_transaction(invalid_tx)
print(f"Result: {result}")  # Returns None (validation failed)

print("\nTest 3: Add valid transaction, then immediately mine")
blockchain.auto_mine = False  # Disable auto-mining for control
valid_tx = {
    "from_address": "CC_ALICE",
    "to_address": "CC_BOB",
    "amount": 10.0,
    "nonce": 0,
    "timestamp": 1234567890.0,
    "signature": "fake_sig",
    "public_key": "fake_key"
}
blockchain.add_transaction(valid_tx)
print(f"Pending transactions: {len(blockchain.pending_transactions)}")

block = blockchain.manual_mine()
print(f"After mining: {len(blockchain.pending_transactions)}")  # Should be 0
print(f"Block created: {block is not None}")

# Output:
# Test 1: Try to mine with empty mempool
# ❌ Caught error: Cannot mine: no pending transactions
#
# Test 2: Try to add invalid transaction (missing fields)
# Result: None
#
# Test 3: Add valid transaction, then immediately mine
# Pending transactions: 1
# After mining: 0
# Block created: True
```

---

## Example 7: Disabling Auto-Mining for Tests

```python
"""
Scenario: Unit testing - want deterministic, fast tests
         without waiting for mining
"""

import unittest

class TestBlockchainTransactions(unittest.TestCase):
    
    def setUp(self):
        # Create blockchain with auto-mining DISABLED for fast tests
        self.blockchain = Blockchain(difficulty=2, auto_mine=False)
    
    def test_transaction_added_to_mempool(self):
        """Test that transaction is added even without mining"""
        tx = {
            "from_address": "CC_SENDER",
            "to_address": "CC_RECIPIENT",
            "amount": 10.0,
            "nonce": 0,
            "timestamp": 1234567890.0,
            "signature": "sig",
            "public_key": "key"
        }
        
        self.blockchain.add_transaction(tx)
        self.assertEqual(len(self.blockchain.pending_transactions), 1)
    
    def test_mining_creates_block(self):
        """Test that manual mining creates valid block"""
        tx = {...}  # Same structure
        
        self.blockchain.add_transaction(tx)
        block = self.blockchain.manual_mine()
        
        self.assertIsNotNone(block)
        self.assertEqual(block['index'], 1)
        self.assertEqual(len(block['transactions']), 2)  # tx + mining reward
    
    def test_multiple_transactions_batched(self):
        """Test that multiple transactions can be mined together"""
        for i in range(5):
            tx = {
                "from_address": f"CC_SENDER_{i}",
                "to_address": "CC_RECIPIENT",
                "amount": 10.0,
                "nonce": 0,
                "timestamp": 1234567890.0 + i,
                "signature": "sig",
                "public_key": "key"
            }
            self.blockchain.add_transaction(tx)
        
        block = self.blockchain.manual_mine()
        
        # 5 user txs + 1 mining reward = 6 total
        self.assertEqual(len(block['transactions']), 6)

if __name__ == '__main__':
    unittest.main()
```

---

## Configuration Patterns

### **Pattern 1: Production-Like (Auto-Mining)**

```python
# Simulates blockchain accepting transactions autonomously
blockchain = Blockchain(
    difficulty=3,        # Realistic difficulty
    mining_reward=50,
    auto_mine=True       # Always enabled
)
```

### **Pattern 2: Testing Pattern (Manual Mining)**

```python
# Fast tests, full control over mining
blockchain = Blockchain(
    difficulty=1,        # Easy mining for speed
    mining_reward=50,
    auto_mine=False      # Manual control
)
```

### **Pattern 3: Hybrid Pattern (Configurable)**

```python
# Allow runtime configuration
class BlockchainManager:
    def __init__(self, is_testing=False):
        self.blockchain = Blockchain(
            difficulty=1 if is_testing else 3,
            mining_reward=50,
            auto_mine=not is_testing
        )

# Usage
dev_chain = BlockchainManager(is_testing=True)    # Fast, manual
prod_chain = BlockchainManager(is_testing=False)  # Production style
```

---

## Summary

**Use Auto-Mining (auto_mine=True) when:**
- Simulating real blockchain behavior
- Building user-facing applications
- Learning blockchain principles
- Want transactions to finalize automatically

**Use Manual Mining (auto_mine=False) when:**
- Unit testing (need speed)
- Batch processing transactions
- Want explicit control
- Testing edge cases

Both approaches maintain full blockchain security and integrity!
