"""
Complete Blockchain Simulation - CipherCash Educational Demo

This script demonstrates a full blockchain lifecycle:
1. Blockchain initialization with genesis block
2. Transaction creation and validation
3. Mining with proof-of-work
4. Balance tracking
5. Chain validation and tampering detection
6. Transaction counting (nonce tracking)

Run: python blockchain_simulation.py
"""

import sys
import time
from datetime import datetime

# Add app directory to path
sys.path.append('app')

from blochain.blockchain import Blockchain


def print_header(title):
    """Print formatted section header"""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


def print_block_info(block, show_transactions=True):
    """Display block information in readable format"""
    print(f"\n  Block #{block['index']}")
    print(f"  ├─ Hash: {block['hash'][:40]}...")
    print(f"  ├─ Previous Hash: {block['previous_hash'][:40]}...")
    print(f"  ├─ Timestamp: {datetime.fromtimestamp(block['timestamp']).strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"  ├─ Nonce: {block['nonce']}")
    print(f"  └─ Transactions: {len(block['transactions'])}")
    
    if show_transactions and block['transactions']:
        for i, tx in enumerate(block['transactions'], 1):
            sender = tx['sender'][:15] if len(tx['sender']) > 15 else tx['sender']
            recipient = tx['recipient'][:15] if len(tx['recipient']) > 15 else tx['recipient']
            print(f"     {i}. {sender:15} → {recipient:15} : {tx['amount']} coins")


def print_balances(blockchain, addresses):
    """Display balance summary for multiple addresses"""
    print("\n  Current Balances:")
    total = 0
    for address in addresses:
        balance = blockchain.get_balance(address)
        tx_count = blockchain.get_transaction_count(address)
        print(f"    {address:15} {balance:8.2f} coins  (sent {tx_count} txs)")
        total += balance
    print(f"    {'-' * 40}")
    print(f"    {'TOTAL':15} {total:8.2f} coins")


def main():
    """Run complete blockchain simulation"""
    
    print_header("CIPHERCASH BLOCKCHAIN SIMULATION")
    print("\n  A simplified educational blockchain demonstrating:")
    print("  • Proof-of-Work consensus")
    print("  • Transaction validation")
    print("  • Chain integrity verification")
    print("  • Balance accounting")
    print("  • Nonce-based replay protection")
    
    # ════════════════════════════════════════════════════════════════
    # STEP 1: Initialize Blockchain
    # ════════════════════════════════════════════════════════════════
    print_header("STEP 1: Blockchain Initialization")
    
    print("\n  Creating blockchain with:")
    print("    - Difficulty: 4 (requires 4 leading zeros)")
    print("    - Mining Reward: 50 coins")
    
    blockchain = Blockchain(difficulty=4, mining_reward=50)
    
    print(f"\n  ✅ Blockchain created!")
    print(f"    - Chain length: {len(blockchain.chain)} block (genesis)")
    print(f"    - Genesis hash: {blockchain.chain[0]['hash'][:40]}...")
    
    # ════════════════════════════════════════════════════════════════
    # STEP 2: First Mining Round (Bootstrap)
    # ════════════════════════════════════════════════════════════════
    print_header("STEP 2: Bootstrap Mining")
    
    print("\n  Alice mines the first block to get initial coins...")
    print("  ⛏️  Mining in progress...")
    
    start_time = time.time()
    blockchain.mine_pending_transactions('Alice')
    mining_time = time.time() - start_time
    
    print(f"  ✅ Block mined in {mining_time:.2f} seconds!")
    print_block_info(blockchain.get_latest_block())
    
    print_balances(blockchain, ['Alice', 'Bob', 'Charlie', 'Miner'])
    
    # ════════════════════════════════════════════════════════════════
    # STEP 3: User Transactions
    # ════════════════════════════════════════════════════════════════
    print_header("STEP 3: Creating Transactions")
    
    print("\n  Alice distributes coins to Bob and Charlie...")
    
    transactions = [
        {'sender': 'Alice', 'recipient': 'Bob', 'amount': 20},
        {'sender': 'Alice', 'recipient': 'Charlie', 'amount': 15}
    ]
    
    for tx in transactions:
        blockchain.add_transaction(tx)
        print(f"    ✓ Added: {tx['sender']} → {tx['recipient']}: {tx['amount']} coins")
    
    print(f"\n  Pending transactions: {len(blockchain.pending_transactions)}")
    print("  ℹ️  Transactions are not yet permanent (waiting to be mined)")
    
    # ════════════════════════════════════════════════════════════════
    # STEP 4: Second Mining Round
    # ════════════════════════════════════════════════════════════════
    print_header("STEP 4: Mining Pending Transactions")
    
    print("\n  Miner1 mines the pending transactions...")
    print("  ⛏️  Mining in progress...")
    
    start_time = time.time()
    blockchain.mine_pending_transactions('Miner1')
    mining_time = time.time() - start_time
    
    print(f"  ✅ Block mined in {mining_time:.2f} seconds!")
    print_block_info(blockchain.get_latest_block())
    
    print(f"\n  Pending transactions: {len(blockchain.pending_transactions)}")
    print("  ✅ Transactions are now PERMANENT (recorded in blockchain)")
    
    print_balances(blockchain, ['Alice', 'Bob', 'Charlie', 'Miner1'])
    
    # ════════════════════════════════════════════════════════════════
    # STEP 5: More Complex Transaction Flow
    # ════════════════════════════════════════════════════════════════
    print_header("STEP 5: Multi-Party Transactions")
    
    print("\n  Bob sends to Charlie, Charlie sends to Alice...")
    
    transactions = [
        {'sender': 'Bob', 'recipient': 'Charlie', 'amount': 8},
        {'sender': 'Charlie', 'recipient': 'Alice', 'amount': 5},
        {'sender': 'Alice', 'recipient': 'Bob', 'amount': 3}
    ]
    
    for tx in transactions:
        blockchain.add_transaction(tx)
        print(f"    ✓ Added: {tx['sender']} → {tx['recipient']}: {tx['amount']} coins")
    
    print("\n  Miner2 mines the block...")
    print("  ⛏️  Mining in progress...")
    
    start_time = time.time()
    blockchain.mine_pending_transactions('Miner2')
    mining_time = time.time() - start_time
    
    print(f"  ✅ Block mined in {mining_time:.2f} seconds!")
    print_block_info(blockchain.get_latest_block())
    
    print_balances(blockchain, ['Alice', 'Bob', 'Charlie', 'Miner1', 'Miner2'])
    
    # ════════════════════════════════════════════════════════════════
    # STEP 6: Transaction Count (Nonce Tracking)
    # ════════════════════════════════════════════════════════════════
    print_header("STEP 6: Transaction Count Analysis")
    
    print("\n  Transaction counts (nonces) for each address:")
    addresses = ['Alice', 'Bob', 'Charlie', 'Miner1', 'Miner2', 'SYSTEM']
    
    for address in addresses:
        count = blockchain.get_transaction_count(address)
        balance = blockchain.get_balance(address)
        print(f"    {address:10} - Sent: {count} txs, Balance: {balance:6.2f} coins")
    
    print("\n  ℹ️  Note: Transaction count = number of transactions SENT")
    print("      Mining rewards (sender=SYSTEM) don't count toward user nonces")
    
    # ════════════════════════════════════════════════════════════════
    # STEP 7: Display Complete Chain
    # ════════════════════════════════════════════════════════════════
    print_header("STEP 7: Complete Blockchain")
    
    print(f"\n  Total blocks: {len(blockchain.chain)}")
    print(f"  Total transactions: {sum(len(block['transactions']) for block in blockchain.chain)}")
    
    for block in blockchain.chain:
        print_block_info(block, show_transactions=True)
    
    # ════════════════════════════════════════════════════════════════
    # STEP 8: Chain Validation
    # ════════════════════════════════════════════════════════════════
    print_header("STEP 8: Blockchain Validation")
    
    print("\n  Validating blockchain integrity...")
    print("    ✓ Checking hash correctness")
    print("    ✓ Checking chain linkage")
    print("    ✓ Checking proof-of-work")
    
    is_valid, error = blockchain.is_chain_valid()
    
    if is_valid:
        print("\n  ✅ Blockchain is VALID!")
        print("    - All hashes are correct")
        print("    - Chain links are intact")
        print("    - All blocks meet difficulty requirement")
    else:
        print(f"\n  ❌ Blockchain is INVALID!")
        print(f"    Error: {error}")
    
    # ════════════════════════════════════════════════════════════════
    # STEP 9: Tampering Detection Demo
    # ════════════════════════════════════════════════════════════════
    print_header("STEP 9: Tampering Detection Demo")
    
    print("\n  Simulating attack: Attacker tries to modify block #2...")
    print("  🔴 Changing transaction amount from 20 to 0.01...")
    
    # Save original value
    original_amount = blockchain.chain[2]['transactions'][0]['amount']
    
    # Tamper with blockchain
    blockchain.chain[2]['transactions'][0]['amount'] = 0.01
    
    print("\n  Running validation...")
    is_valid, error = blockchain.is_chain_valid()
    
    if not is_valid:
        print("\n  ✅ TAMPERING DETECTED!")
        print(f"    Error: {error[:120]}...")
        print("\n    Why attack failed:")
        print("    1. Changing data changes the hash")
        print("    2. Stored hash doesn't match recalculated hash")
        print("    3. Cryptographic verification catches any tampering")
    
    # Restore original value
    blockchain.chain[2]['transactions'][0]['amount'] = original_amount
    
    print("\n  Blockchain restored to original state.")
    is_valid, _ = blockchain.is_chain_valid()
    print(f"  Validation after restore: {'✅ VALID' if is_valid else '❌ INVALID'}")
    
    # ════════════════════════════════════════════════════════════════
    # STEP 10: Summary Statistics
    # ════════════════════════════════════════════════════════════════
    print_header("STEP 10: Blockchain Statistics")
    
    total_supply = sum(blockchain.get_balance(addr) for addr in 
                      ['Alice', 'Bob', 'Charlie', 'Miner1', 'Miner2'])
    blocks_mined = len(blockchain.chain) - 1  # Exclude genesis
    expected_supply = blocks_mined * blockchain.mining_reward
    
    print(f"\n  Chain Statistics:")
    print(f"    Total blocks: {len(blockchain.chain)}")
    print(f"    Blocks mined: {blocks_mined}")
    print(f"    Mining difficulty: {blockchain.difficulty}")
    print(f"    Block reward: {blockchain.mining_reward} coins")
    
    print(f"\n  Economic Statistics:")
    print(f"    Total supply: {total_supply} coins")
    print(f"    Expected supply: {expected_supply} coins")
    print(f"    Conservation verified: {'✅' if total_supply == expected_supply else '❌'}")
    
    total_txs = sum(len(block['transactions']) for block in blockchain.chain)
    user_txs = total_txs - blocks_mined  # Exclude mining rewards
    print(f"\n  Transaction Statistics:")
    print(f"    Total transactions: {total_txs}")
    print(f"    User transactions: {user_txs}")
    print(f"    Mining rewards: {blocks_mined}")
    
    # ════════════════════════════════════════════════════════════════
    # Conclusion
    # ════════════════════════════════════════════════════════════════
    print_header("SIMULATION COMPLETE")
    
    print("\n  ✅ Successfully demonstrated:")
    print("    • Genesis block creation")
    print("    • Transaction validation and pooling")
    print("    • Proof-of-work mining")
    print("    • Balance calculation")
    print("    • Chain integrity verification")
    print("    • Tampering detection")
    print("    • Transaction counting (nonce tracking)")
    
    print("\n  📚 Key blockchain concepts illustrated:")
    print("    • Immutability through cryptographic hashing")
    print("    • Distributed consensus via proof-of-work")
    print("    • Transparent transaction history")
    print("    • Economic incentives (mining rewards)")
    print("    • Security through computational cost")
    
    print("\n  Thank you for exploring CipherCash blockchain!")
    print("=" * 70 + "\n")


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n  ⚠️  Simulation interrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n\n  ❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
