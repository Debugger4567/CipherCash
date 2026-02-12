"""
Quick Start - Minimal Blockchain Example

A minimal demonstration of the CipherCash blockchain.
Perfect for quick testing and learning the basics.

Run: python quick_start.py
"""

import sys
sys.path.append('app')

from blochain.blockchain import Blockchain

# Create blockchain
print("Creating blockchain...")
blockchain = Blockchain(difficulty=3, mining_reward=50)
print(f"✅ Genesis block created: {blockchain.chain[0]['hash'][:20]}...\n")

# Mine first block
print("Alice mines initial block...")
blockchain.mine_pending_transactions('Alice')
print(f"✅ Alice balance: {blockchain.get_balance('Alice')} coins\n")

# Create transactions
print("Creating transactions...")
blockchain.add_transaction({'sender': 'Alice', 'recipient': 'Bob', 'amount': 30})
blockchain.add_transaction({'sender': 'Alice', 'recipient': 'Charlie', 'amount': 10})
print(f"✅ {len(blockchain.pending_transactions)} transactions pending\n")

# Mine transactions
print("Mining pending transactions...")
blockchain.mine_pending_transactions('Miner')
print("✅ Transactions mined!\n")

# Check balances
print("Final balances:")
for address in ['Alice', 'Bob', 'Charlie', 'Miner']:
    balance = blockchain.get_balance(address)
    tx_count = blockchain.get_transaction_count(address)
    print(f"  {address:10} {balance:6.1f} coins  (sent {tx_count} txs)")

# Validate chain
print("\nValidating blockchain...")
is_valid, error = blockchain.is_chain_valid()
print(f"✅ Chain is {'VALID' if is_valid else 'INVALID'}")

print(f"\nBlockchain info:")
print(f"  Blocks: {len(blockchain.chain)}")
print(f"  Total transactions: {sum(len(b['transactions']) for b in blockchain.chain)}")
