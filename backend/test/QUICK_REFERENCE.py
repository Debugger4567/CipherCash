"""
BLOCKCHAIN QUICK REFERENCE CARD
================================

Quick lookup for all blockchain methods and usage patterns.
"""

QUICK_REFERENCE = """
╔══════════════════════════════════════════════════════════════════════════════╗
║                    CIPHERCASH BLOCKCHAIN QUICK REFERENCE                     ║
╚══════════════════════════════════════════════════════════════════════════════╝

┌──────────────────────────────────────────────────────────────────────────────┐
│ INITIALIZATION                                                               │
└──────────────────────────────────────────────────────────────────────────────┘

from blochain.blockchain import Blockchain

# Create blockchain
bc = Blockchain(difficulty=4, mining_reward=50)

# Access attributes
bc.chain                    # List of all blocks
bc.pending_transactions     # Transactions waiting to be mined
bc.mining_reward           # Coins awarded per block (default: 50)
bc.difficulty              # Number of leading zeros required (default: 4)


┌──────────────────────────────────────────────────────────────────────────────┐
│ TRANSACTION OPERATIONS                                                       │
└──────────────────────────────────────────────────────────────────────────────┘

# Add transaction (validates structure)
bc.add_transaction({
    'sender': 'Alice',      # Required: string, non-empty
    'recipient': 'Bob',     # Required: string, non-empty
    'amount': 50           # Required: number > 0
})
# Returns: True on success
# Raises: ValueError if invalid

# Check pending transactions
len(bc.pending_transactions)  # Number waiting to be mined


┌──────────────────────────────────────────────────────────────────────────────┐
│ MINING OPERATIONS                                                            │
└──────────────────────────────────────────────────────────────────────────────┘

# Mine pending transactions into new block
block = bc.mine_pending_transactions('MinerAddress')
# - Bundles pending transactions
# - Adds mining reward (SYSTEM → MinerAddress)
# - Performs proof-of-work
# - Adds block to chain
# - Clears pending pool
# Returns: The mined block dictionary

# Mine a specific block (low-level)
nonce, hash = bc.mine_block(block_dict)
# - Finds valid nonce (proof-of-work)
# - Returns (nonce, hash) tuple
# Note: Usually use mine_pending_transactions() instead


┌──────────────────────────────────────────────────────────────────────────────┐
│ QUERY OPERATIONS                                                             │
└──────────────────────────────────────────────────────────────────────────────┘

# Get latest block
latest = bc.get_latest_block()
# Returns: Most recent block in chain

# Get balance
balance = bc.get_balance('Alice')
# Scans all blocks
# Returns: float (can be negative if overspent)
# Formula: Σ(received) - Σ(sent)

# Get transaction count (nonce)
count = bc.get_transaction_count('Alice')
# Counts transactions SENT by address
# Returns: int (number of outgoing transactions)
# Use: Next transaction nonce, replay prevention


┌──────────────────────────────────────────────────────────────────────────────┐
│ VALIDATION OPERATIONS                                                        │
└──────────────────────────────────────────────────────────────────────────────┘

# Validate entire chain
is_valid, error = bc.is_chain_valid()
# Checks:
#   1. Hash correctness (data integrity)
#   2. Chain linkage (no broken links)
#   3. Difficulty compliance (proper mining)
# Returns: (bool, error_message_or_None)

# Calculate block hash
hash = bc.calculate_block_hash(block)
# Deterministic SHA-256 hash
# Returns: 64-character hex string


┌──────────────────────────────────────────────────────────────────────────────┐
│ BLOCK STRUCTURE                                                              │
└──────────────────────────────────────────────────────────────────────────────┘

block = {
    'index': 1,                    # Block number (0 = genesis)
    'timestamp': 1234567890.5,     # Unix timestamp
    'transactions': [              # List of transaction dicts
        {'sender': 'A', 'recipient': 'B', 'amount': 50}
    ],
    'previous_hash': '0000abc...',  # Links to parent block
    'nonce': 54821,                # Proof-of-work solution
    'hash': '0000def...'           # Block's unique identifier
}


┌──────────────────────────────────────────────────────────────────────────────┐
│ TRANSACTION STRUCTURE                                                        │
└──────────────────────────────────────────────────────────────────────────────┘

transaction = {
    'sender': 'Alice',      # String: Who sends coins
    'recipient': 'Bob',     # String: Who receives coins
    'amount': 50           # Number: How many coins (> 0)
}

# Special case: Mining reward
mining_reward_tx = {
    'sender': 'SYSTEM',           # Special: coin creation
    'recipient': 'MinerAddress',  # Miner gets reward
    'amount': 50                  # Block reward
}


┌──────────────────────────────────────────────────────────────────────────────┐
│ COMMON PATTERNS                                                              │
└──────────────────────────────────────────────────────────────────────────────┘

# Bootstrap: Get initial coins
bc.mine_pending_transactions('Alice')
# Alice receives mining reward (50 coins)

# Send coins
bc.add_transaction({'sender': 'Alice', 'recipient': 'Bob', 'amount': 30})
bc.mine_pending_transactions('Miner')
# Transaction confirmed, Miner gets reward

# Check if address can afford transaction
if bc.get_balance('Alice') >= 100:
    bc.add_transaction({'sender': 'Alice', 'recipient': 'Bob', 'amount': 100})
else:
    print("Insufficient funds")

# Display all balances
addresses = ['Alice', 'Bob', 'Charlie']
for addr in addresses:
    balance = bc.get_balance(addr)
    tx_count = bc.get_transaction_count(addr)
    print(f"{addr}: {balance} coins (sent {tx_count} txs)")

# Verify chain integrity
is_valid, error = bc.is_chain_valid()
if not is_valid:
    print(f"Chain invalid: {error}")


┌──────────────────────────────────────────────────────────────────────────────┐
│ DIFFICULTY GUIDE                                                             │
└──────────────────────────────────────────────────────────────────────────────┘

Difficulty | Leading Zeros | Avg Attempts | Time (approx)
-----------+---------------+--------------+---------------
     1     |      "0"      |      16      | milliseconds
     2     |     "00"      |     256      | seconds
     3     |    "000"      |    4,096     | ~10 seconds
     4     |   "0000"      |   65,536     | ~2 minutes
     5     |  "00000"      | 1,048,576    | ~30 minutes
     6     | "000000"      | 16,777,216   | ~8 hours

Recommendation: Use 2-4 for education/testing


┌──────────────────────────────────────────────────────────────────────────────┐
│ ERROR HANDLING                                                               │
└──────────────────────────────────────────────────────────────────────────────┘

# Invalid transaction structure
try:
    bc.add_transaction({'sender': 'Alice'})  # Missing fields
except ValueError as e:
    print(f"Error: {e}")
    # "Transaction missing required field: 'recipient'"

# Invalid miner address
try:
    bc.mine_pending_transactions('')  # Empty address
except ValueError as e:
    print(f"Error: {e}")
    # "miner_address must be a non-empty string"

# Invalid address query
try:
    bc.get_balance(None)  # None instead of string
except ValueError as e:
    print(f"Error: {e}")
    # "address must be a non-empty string"


┌──────────────────────────────────────────────────────────────────────────────┐
│ PERFORMANCE TIPS                                                             │
└──────────────────────────────────────────────────────────────────────────────┘

- Lower difficulty for faster testing (2-3)
- Balance/count queries scan entire chain (slow for large chains)
- Mining time exponential with difficulty (16^n attempts)
- Each block adds ~2-5 seconds at difficulty 4
- Cache balances if querying frequently


┌──────────────────────────────────────────────────────────────────────────────┐
│ VALIDATION RESULTS                                                           │
└──────────────────────────────────────────────────────────────────────────────┘

# Valid chain
is_valid, error = bc.is_chain_valid()
# (True, None)

# Tampered block
bc.chain[2]['transactions'][0]['amount'] = 999
is_valid, error = bc.is_chain_valid()
# (False, "Block #2: Hash mismatch! ...")

# Broken link
bc.chain[2]['previous_hash'] = '0000fakehash'
is_valid, error = bc.is_chain_valid()
# (False, "Block #2: Chain linkage broken! ...")

# Fake mining
bc.chain[2]['hash'] = 'abc123...'  # No leading zeros
is_valid, error = bc.is_chain_valid()
# (False, "Block #2: Insufficient proof-of-work! ...")


┌──────────────────────────────────────────────────────────────────────────────┐
│ COMPLETE EXAMPLE                                                             │
└──────────────────────────────────────────────────────────────────────────────┘

# Create and use blockchain
bc = Blockchain(difficulty=3, mining_reward=50)

# Bootstrap
bc.mine_pending_transactions('Alice')
print(f"Alice: {bc.get_balance('Alice')} coins")  # 50

# Transactions
bc.add_transaction({'sender': 'Alice', 'recipient': 'Bob', 'amount': 20})
bc.add_transaction({'sender': 'Alice', 'recipient': 'Charlie', 'amount': 15})
bc.mine_pending_transactions('Miner')

# Check results
print(f"Alice: {bc.get_balance('Alice')}")      # 15
print(f"Bob: {bc.get_balance('Bob')}")          # 20
print(f"Charlie: {bc.get_balance('Charlie')}")  # 15
print(f"Miner: {bc.get_balance('Miner')}")      # 50

# Validate
is_valid, error = bc.is_chain_valid()
print(f"Valid: {is_valid}")  # True

# Statistics
print(f"Blocks: {len(bc.chain)}")
print(f"Alice sent: {bc.get_transaction_count('Alice')} transactions")


┌──────────────────────────────────────────────────────────────────────────────┐
│ SPECIAL ADDRESSES                                                            │
└──────────────────────────────────────────────────────────────────────────────┘

'SYSTEM'  - Special sender for mining rewards (creates new coins)
            Balance will be negative (infinite money supply)
            Don't query balance, it's not a real user

Regular   - Any other string is a user address
            Can send and receive coins
            Balance calculated from transaction history


┌──────────────────────────────────────────────────────────────────────────────┐
│ KEY FORMULAS                                                                 │
└──────────────────────────────────────────────────────────────────────────────┘

Balance = Σ(Incoming) - Σ(Outgoing)
        = Σ(recipient=address) - Σ(sender=address)

Transaction Count = Count(sender=address)

Expected Mining Attempts = 16^difficulty

Total Supply = blocks_mined × mining_reward

Hash = SHA256(index + timestamp + transactions + previous_hash + nonce)


╔══════════════════════════════════════════════════════════════════════════════╗
║                            RUN SIMULATIONS                                   ║
╚══════════════════════════════════════════════════════════════════════════════╝

cd backend
python blockchain_simulation.py   # Full 10-step demo
python quick_start.py             # Quick example
python blockchain_flow_diagram.py # Visual flow

"""

if __name__ == '__main__':
    print(QUICK_REFERENCE)
