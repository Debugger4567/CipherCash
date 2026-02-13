# CipherCash Auto-Mining: Complete Reference Guide

## 📋 Table of Contents

1. [Quick Start](#quick-start)
2. [Architecture Overview](#architecture-overview)
3. [API Reference](#api-reference)
4. [Edge Cases](#edge-cases)
5. [Examples](#examples)
6. [Troubleshooting](#troubleshooting)
7. [File Manifest](#file-manifest)

---

## Quick Start

### Installation/Setup (No package required - code changes already made)

```python
from app.blockchain.blockchain import Blockchain, SYSTEM_MINER

# Auto-mining enabled (simplest usage)
blockchain = Blockchain()
block = blockchain.add_transaction(tx_dict)  # Auto-mines!

# Or with manual control
blockchain = Blockchain(auto_mine=False)
blockchain.add_transaction(tx_dict)          # Just queues
blockchain.manual_mine()                      # Explicit mining
```

### Three Operating Modes

```python
# MODE 1: Auto-Mining (DEFAULT)
blockchain = Blockchain(auto_mine=True)
result = blockchain.add_transaction(tx_dict)
# result is the mined block or None

# MODE 2: Manual Mining
blockchain = Blockchain(auto_mine=False)
blockchain.add_transaction(tx_dict)
block = blockchain.manual_mine()
# block is the mined block

# MODE 3: Hybrid (Control with manual_mine() even if auto_mine=True)
blockchain = Blockchain(auto_mine=True)
blockchain.auto_mine = False  # Disable at runtime
blockchain.add_transaction(tx_dict)  # Won't auto-mine now
block = blockchain.manual_mine()  # Manual mine instead
```

---

## Architecture Overview

### Components

```
┌──────────────────────────────────────────────────────────┐
│                     Blockchain Class                      │
├──────────────────────────────────────────────────────────┤
│                                                           │
│  PUBLIC API:                                            │
│  ├─ __init__()              Initialize blockchain        │
│  ├─ add_transaction()        Add tx + auto-mine trigger   │
│  ├─ manual_mine()            Explicit mining             │
│  ├─ mine_pending_transactions() Lower-level mining       │
│  ├─ is_chain_valid()         Validate entire blockchain   │
│  ├─ get_balance()            Get address balance         │
│  └─ get_transaction_count()  Get nonce for address      │
│                                                           │
│  INTERNAL API:                                           │
│  ├─ _trigger_auto_mine()     Auto-mining engine         │
│  └─ _calculate_hash()        Hash calculation          │
│                                                           │
│  STATE:                                                  │
│  ├─ chain: List[Block]       Blockchain data            │
│  ├─ pending_transactions     Mempool                    │
│  ├─ auto_mine: bool          Feature flag               │
│  ├─ _is_mining: bool         Re-entrancy guard          │
│  └─ _mining_lock: Lock       Thread synchronization     │
│                                                           │
└──────────────────────────────────────────────────────────┘
```

### Data Flow

```
Transaction Created → Signed by user → add_transaction()
                                             ↓
                                    Check fields ✓
                                             ↓
                                    Add to mempool
                                             ↓
                                    auto_mine=True?
                     ┌────────────No────────────┐
                     ↓                          ↓
                   return None          _trigger_auto_mine()
                                              ↓
                                    _is_mining? → return None
                                              ↓
                                    pending empty? → return None
                                              ↓
                                    Set _is_mining=True
                                              ↓
                                    mine_pending_transactions()
                                              ↓
                                    Create mining reward tx
                                              ↓
                                    Bundle user txs + reward
                                              ↓
                                    Solve proof-of-work
                                              ↓
                                    Add block to chain
                                              ↓
                                    Clear mempool
                                              ↓
                                    Set _is_mining=False
                                              ↓
                                    Return block dict
```

---

## API Reference

### Constants

#### `SYSTEM_MINER`

```python
from app.blockchain.blockchain import SYSTEM_MINER

print(SYSTEM_MINER)  # "CC_SYSTEM_MINER_AUTO"
```

- **Type:** `str`
- **Value:** `"CC_SYSTEM_MINER_AUTO"`
- **Purpose:** Default miner address for automatic mining
- **Usage:** Mining rewards go to this address when using auto-mining

---

### Class: Blockchain

#### `__init__(difficulty=2, mining_reward=50, auto_mine=True)`

```python
blockchain = Blockchain(
    difficulty=2,          # Hash difficulty (leading zeros)
    mining_reward=50,      # Coins per mined block
    auto_mine=True         # Enable automatic mining
)
```

**Parameters:**

| Parameter | Type | Default | Notes |
|-----------|------|---------|-------|
| `difficulty` | int | 2 | Higher = harder mining = slower blocks |
| `mining_reward` | float | 50 | Coins created per block |
| `auto_mine` | bool | True | Auto-mine on transaction arrival |

**Returns:** Blockchain instance

**Raises:** None

**Example:**
```python
# Fast mining for testing
test_chain = Blockchain(difficulty=1, auto_mine=False)

# Realistic mining
prod_chain = Blockchain(difficulty=4, mining_reward=100, auto_mine=True)
```

---

#### `add_transaction(transaction_dict) → dict | None`

```python
block = blockchain.add_transaction({
    "from_address": "CC_ALICE",
    "to_address": "CC_BOB",
    "amount": 10.0,
    "nonce": 0,
    "timestamp": 1234567890.0,
    "signature": "base64_encoded_signature",
    "public_key": "-----BEGIN PUBLIC KEY-----\n..."
})
```

**Parameters:**

| Parameter | Type | Required | Notes |
|-----------|------|----------|-------|
| `transaction_dict` | dict | Yes | Transaction data from `Transaction.to_dict()` |

**Required fields in `transaction_dict`:**
- `from_address` (str or None)
- `to_address` (str)
- `amount` (float)
- `nonce` (int)
- `timestamp` (float)
- `signature` (str)
- `public_key` (str)

**Returns:**

| Case | Returns |
|------|---------|
| `auto_mine=True`, mining triggered | `dict` - the mined block |
| `auto_mine=True`, mining prevented | `None` - (re-entrancy guard) |
| `auto_mine=False` | `None` - just queued |
| Invalid transaction | `None` - validation failed |

**Raises:** None (returns None for errors)

**Side effects:**
- Transaction added to `pending_transactions`
- If `auto_mine=True`, may trigger mining
- If mining happens, `pending_transactions` is cleared

**Example:**
```python
# Auto-mining enabled
result = blockchain.add_transaction(tx_dict)
if result:
    print(f"Mined in block #{result['index']}")
else:
    print("Transaction queued or mining prevented")

# Manual mining
result = blockchain.add_transaction(tx_dict)
if result is None:
    print("Just added to mempool")
    blockchain.manual_mine()
```

---

#### `manual_mine(miner_address=None) → dict`

```python
block = blockchain.manual_mine()
# Uses SYSTEM_MINER address

block = blockchain.manual_mine(miner_address="CC_CUSTOM_MINER")
# Uses custom address
```

**Parameters:**

| Parameter | Type | Default | Notes |
|-----------|------|---------|-------|
| `miner_address` | str | None | Address to receive reward; uses SYSTEM_MINER if None |

**Returns:** `dict` - the mined block

**Raises:**
- `ValueError` - if no pending transactions
- `RuntimeError` - if mining already in progress

**Side effects:**
- Mines all pending transactions
- Clears `pending_transactions`
- Blocks until mining completes (synchronous)

**Example:**
```python
blockchain = Blockchain(auto_mine=False)

# Add 3 transactions
blockchain.add_transaction(tx1)
blockchain.add_transaction(tx2)
blockchain.add_transaction(tx3)

# Mine all at once
block = blockchain.manual_mine()
# block contains 3 user txs + 1 mining reward
```

---

#### `mine_pending_transactions(miner_address)`

```python
block = blockchain.mine_pending_transactions("CC_ALICE")
```

**⚠️ Lower-level method - use `manual_mine()` instead**

**Parameters:**

| Parameter | Type | Required |
|-----------|------|----------|
| `miner_address` | str | Yes |

**Returns:** `dict` - mined block

**Raises:** `ValueError` if no pending transactions

---

#### `is_chain_valid() → tuple[bool, str | None]`

```python
is_valid, error = blockchain.is_chain_valid()

if is_valid:
    print("✅ Chain is valid")
else:
    print(f"❌ {error}")
```

**Returns:** `(is_valid, error_message)`

| is_valid | error_message | Meaning |
|----------|---------------|---------|
| `True` | `None` | Chain integrity verified |
| `False` | "Block #X: Hash mismatch..." | Data tampered |
| `False` | "Block #X: Chain linkage broken" | Block sequence broken |
| `False` | "Block #X: Insufficient PoW" | Difficulty not satisfied |

**Example:**
```python
is_valid, error = blockchain.is_chain_valid()
if not is_valid:
    print(f"Chain compromised: {error}")
    # Handle security breach
```

---

#### `get_balance(address) → float`

```python
balance = blockchain.get_balance("CC_ALICE")
print(f"Alice has {balance} CC")
```

**Parameters:**

| Parameter | Type | Notes |
|-----------|------|-------|
| `address` | str | Wallet address |

**Returns:** `float` - current balance

**Notes:**
- Scans entire blockchain
- O(n*m) complexity (n blocks × m transactions)
- Can be negative if no balance checking implemented

**Example:**
```python
alice_balance = blockchain.get_balance(alice_address)
bob_balance = blockchain.get_balance(bob_address)
system_balance = blockchain.get_balance("CC_SYSTEM_MINER_AUTO")

print(f"Total coins: {alice_balance + bob_balance + system_balance}")
```

---

#### `get_transaction_count(address) → int`

```python
nonce = blockchain.get_transaction_count("CC_ALICE")
print(f"Alice's next nonce: {nonce}")
```

**Parameters:**

| Parameter | Type | Notes |
|-----------|------|-------|
| `address` | str | Wallet address |

**Returns:** `int` - number of transactions sent (= next nonce)

**Example:**
```python
# Alice wants to send a transaction
alice_nonce = blockchain.get_transaction_count(alice_address)
tx = Transaction(alice_address, bob_address, 10.0, nonce=alice_nonce)
tx.sign(alice_private)
blockchain.add_transaction(tx.to_dict())
```

---

### Instance Variables

#### `auto_mine: bool`

```python
blockchain.auto_mine = True   # Enable auto-mining
blockchain.auto_mine = False  # Disable auto-mining
```

**Can be changed at runtime!**

```python
blockchain = Blockchain(auto_mine=True)
blockchain.add_transaction(tx1)  # Auto-mined

blockchain.auto_mine = False
blockchain.add_transaction(tx2)  # Just queued
blockchain.manual_mine()         # Explicit mining
```

---

#### `pending_transactions: list[dict]`

```python
print(f"Pending: {len(blockchain.pending_transactions)} txs")

for tx in blockchain.pending_transactions:
    print(f"{tx['from_address']} -> {tx['to_address']}: {tx['amount']}")
```

**Read-only (don't modify directly):**
```python
# ❌ BAD
blockchain.pending_transactions.append(fake_tx)

# ✅ GOOD
blockchain.add_transaction(tx)  # Use API
```

---

#### `chain: list[dict]`

```python
print(f"Blockchain length: {len(blockchain.chain)}")
print(f"Latest block: {blockchain.chain[-1]}")

for i, block in enumerate(blockchain.chain):
    print(f"Block #{block['index']}: {block['hash'][:12]}...")
```

**Read-only (don't modify directly):**
```python
# ❌ BAD
blockchain.chain.append(fake_block)

# ✅ GOOD
blockchain.add_transaction(tx)  # Mining adds to chain
```

---

#### `_is_mining: bool` (Private)

```python
while blockchain._is_mining:
    time.sleep(0.1)  # Wait for mining to complete
print("Mining done!")
```

**⚠️ Don't modify directly! Private variable.**

---

### Methods Summary Table

| Method | Signature | Returns | Blocks | Raises |
|--------|-----------|---------|--------|--------|
| `add_transaction()` | `(tx_dict)` | `block \| None` | YES | No |
| `manual_mine()` | `(addr=None)` | `dict` | YES | ValueError, RuntimeError |
| `mine_pending()` | `(addr)` | `dict` | YES | ValueError |
| `is_chain_valid()` | `()` | `(bool, str)` | No | No |
| `get_balance()` | `(addr)` | `float` | No | No |
| `get_transaction_count()` | `(addr)` | `int` | No | No |
| `_trigger_auto_mine()` | `()` | `block \| None` | YES | No |

---

## Edge Cases

### Case 1: Empty Transaction Stream

```python
blockchain = Blockchain(auto_mine=True)
# Never call add_transaction()
# Mining never happens automatically
# pending_transactions stays empty []
```

**Behavior:** No mining occurs until first transaction

---

### Case 2: Rapid Transaction Arrival

```python
blockchain = Blockchain(auto_mine=True, difficulty=3)

# Expect ~10 seconds per block
blockchain.add_transaction(tx1)  # BLOCKS for 10 seconds (mining)
blockchain.add_transaction(tx2)  # BLOCKS for 10 seconds (mining)
blockchain.add_transaction(tx3)  # BLOCKS for 10 seconds (mining)
```

**Behavior:** Sequential mining, each transaction triggers its own block

**Better approach:**
```python
blockchain = Blockchain(auto_mine=False)

blockchain.add_transaction(tx1)  # Instant
blockchain.add_transaction(tx2)  # Instant
blockchain.add_transaction(tx3)  # Instant

blockchain.manual_mine()  # One block with 3 txs
```

---

### Case 3: Mining in Progress + New Transaction

```python
blockchain = Blockchain(auto_mine=True, difficulty=5)  # Hard mining

# Thread A
blockchain.add_transaction(tx1)  # Start mining (takes 30 seconds)

# Thread B (while mining)
tx1.signature = "hacked"  # Tamper with tx
blockchain.add_transaction(tx1)  # Won't trigger mining (guard returns None)
                                  # tx1 sits in mempool
                                  # Block #1 mining still in progress
```

**Behavior:** Guard clause prevents re-entrancy; tampered tx queued for next block

---

### Case 4: Mining Failure (Exception During Proof-of-Work)

```python
# Hypothetically (SHA256 is unlikely to fail):
# But exception handling is in place

try:
    blockchain.add_transaction(tx)  # Exception during mining_block()
except:
    # _is_mining flag is cleared in finally block
    # Next mining attempt can proceed
    pass
```

**Behavior:** Flag cleanup guaranteed by `finally` block

---

### Case 5: Very High Difficulty

```python
blockchain = Blockchain(difficulty=30)  # 30 leading zeros
blockchain.add_transaction(tx)
# Blocks for... potentially forever
# Probability of hash with 30 leading zeros ≈ 1 in 10^-9
```

**Behavior:** Mining never completes (application hangs)

**Prevention:** Use reasonable difficulty
```python
difficulty=4  # ~256 attempts on average
difficulty=5  # ~4096 attempts
difficulty=6  # ~65k attempts
```

---

### Case 6: Duplicate Transactions

```python
blockchain = Blockchain(auto_mine=False)

tx = {
    "from_address": "CC_ALICE",
    "to_address": "CC_BOB",
    "amount": 10.0,
    ...
}

blockchain.add_transaction(tx)
blockchain.add_transaction(tx)  # Same tx again!
blockchain.manual_mine()

# Block contains tx twice!
# Alice's balance is -20, not -10
```

**Behavior:** No deduplication (vulnerability)

**Workaround:** Check transaction IDs before adding
```python
added_txs = set()

def add_tx_safe(blockchain, tx_dict):
    tx_id = hashlib.sha256(...).hexdigest()
    if tx_id in added_txs:
        return None  # Duplicate
    added_txs.add(tx_id)
    return blockchain.add_transaction(tx_dict)
```

---

## Examples

### Example 1: Simple Payment

```python
from app.blockchain.blockchain import Blockchain, SYSTEM_MINER
from app.blockchain.transaction import Transaction
from app.blockchain.wallet import generate_keypair, get_address_from_public_key

# Setup
blockchain = Blockchain()

alice_priv, alice_pub = generate_keypair(password="alice_pass")
alice_addr = get_address_from_public_key(alice_pub)

bob_priv, bob_pub = generate_keypair(password="bob_pass")
bob_addr = get_address_from_public_key(bob_pub)

# Transaction
tx = Transaction(alice_addr, bob_addr, 10.0, nonce=0)
tx.sign(alice_priv, password="alice_pass")
tx.public_key = alice_pub

# Send (auto-mines)
block = blockchain.add_transaction(tx.to_dict())

# Results
print(f"Block #{block['index']} created")
print(f"Alice: {blockchain.get_balance(alice_addr)} CC")
print(f"Bob: {blockchain.get_balance(bob_addr)} CC")
print(f"System: {blockchain.get_balance(SYSTEM_MINER)} CC")
```

---

### Example 2: Batch Processing

```python
blockchain = Blockchain(auto_mine=False)

# Collect transactions from users
transactions = collect_from_users()  # 1000 transactions

# Add all to mempool
for tx in transactions:
    blockchain.add_transaction(tx)

# Mine once
block = blockchain.manual_mine()

print(f"Mined {len(block['transactions'])-1} user transactions in 1 block")
```

---

### Example 3: Custom Miner

```python
blockchain = Blockchain(auto_mine=False, mining_reward=100)

alice_addr = ...
block =blockchain.manual_mine(miner_address=alice_addr)

# Mining reward (100 CC) goes to alice_addr
assert block['transactions'][-1]['to_address'] == alice_addr
```

---

## Troubleshooting

### Problem: Mining seems stuck

**Diagnosis:**
```python
print(f"Is mining? {blockchain._is_mining}")
print(f"Pending count: {len(blockchain.pending_transactions)}")
print(f"Auto mining: {blockchain.auto_mine}")
```

**Solutions:**
1. **High difficulty:** Reduce `difficulty` parameter
2. **Thread deadlock:** Check for concurrent mining
3. **Machine too slow:** Lower difficulty or optimize hash calculation

---

### Problem: Transactions not mining

**Diagnosis:**
```python
print(f"auto_mine = {blockchain.auto_mine}")
print(f"pending_transactions = {blockchain.pending_transactions}")
```

**Solutions:**
1. **auto_mine=False:** Call `manual_mine()`
2. **Mempool empty:** Add transactions first
3. **Mining flag stuck:** Check `_is_mining`

---

### Problem: Balance shows negative

**Diagnosis:**
```python
balance = blockchain.get_balance(address)
print(f"Balance: {balance}")
# Negative means more coins sent than received
```

**Solutions:**
(This is a vulnerability - no balance checks implemented)
1. Check transaction history
2. Disable auto_mine, manually review transactions
3. Implement balance checking in `Transaction.is_valid()`

---

## File Manifest

### Modified Files

- **[blockchain.py](blockchain.py)**
  - Added: `SYSTEM_MINER` constant
  - Added: `auto_mine` parameter to `__init__`
  - Added: `_mining_lock`, `_is_mining` variables
  - Modified: `add_transaction()` method
  - Modified: `mine_pending_transactions()` method
  - Added: `_trigger_auto_mine()` method
  - Added: `manual_mine()` method

### New Documentation Files

- **[AUTO_MINING_ARCHITECTURE.md](AUTO_MINING_ARCHITECTURE.md)**
  - Technical deep-dive of architecture
  - All edge cases explained
  - Execution flow diagrams
  - Determinism guarantees

- **[AUTO_MINING_EXAMPLES.md](AUTO_MINING_EXAMPLES.md)**
  - 7 practical examples
  - Real-world scenarios
  - Error handling patterns
  - Configuration patterns

- **[AUTO_MINING_SUMMARY.md](AUTO_MINING_SUMMARY.md)**
  - Before/after comparison
  - Complete state machine
  - Guard clauses explained
  - Backward compatibility notes

- **[AUTO_MINING_REFERENCE.md](AUTO_MINING_REFERENCE.md)**
  - This file
  - API documentation
  - Method signatures
  - Complete reference

- **[verify_auto_mining.py](verify_auto_mining.py)**
  - Verification script
  - 6 automated tests
  - Run: `python verify_auto_mining.py`

---

## Quick Reference

```python
# SIMPLEST USAGE
blockchain = Blockchain()
block = blockchain.add_transaction(tx_dict)

# WITH OPTIONS
blockchain = Blockchain(
    difficulty=3,
    mining_reward=100,
    auto_mine=True
)

# MANUAL CONTROL
blockchain.auto_mine = False
blockchain.add_transaction(tx1)
blockchain.add_transaction(tx2)
blockchain.manual_mine()

# CHECK STATUS
print(blockchain.get_balance(address))
print(blockchain.get_transaction_count(address))
is_valid, error = blockchain.is_chain_valid()

# DEBUGGING
print(f"Pending: {len(blockchain.pending_transactions)}")
print(f"Chain length: {len(blockchain.chain)}")
print(f"Mining? {blockchain._is_mining}")
```

---

## Version History

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2026-02-12 | Initial auto-mining implementation |

---

## Support

**Questions or issues? Check:**

1. [AUTO_MINING_ARCHITECTURE.md](AUTO_MINING_ARCHITECTURE.md) - Deep technical dive
2. [AUTO_MINING_EXAMPLES.md](AUTO_MINING_EXAMPLES.md) - Working code examples
3. [verify_auto_mining.py](verify_auto_mining.py) - Test suite
4. **Comments in blockchain.py** - Inline documentation

---

**Happy mining! 🔨⛏️**
