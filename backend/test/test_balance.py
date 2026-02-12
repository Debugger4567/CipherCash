"""
Quick test to verify get_balance() implementation
"""
import sys
sys.path.append('app')

from blochain.blockchain import Blockchain

def test_get_balance():
    print("=== Testing get_balance() ===\n")
    
    # Create blockchain
    bc = Blockchain(difficulty=2, mining_reward=50)
    
    # Test 1: Address never used
    print("Test 1: Address never used")
    balance = bc.get_balance('UnknownUser')
    print(f"  Balance: {balance}")
    assert balance == 0, "Should be 0 for unused address"
    print("  ✅ Pass\n")
    
    # Test 2: Mining reward
    print("Test 2: Mining reward")
    bc.mine_pending_transactions('Alice')
    balance = bc.get_balance('Alice')
    print(f"  Alice balance: {balance}")
    assert balance == 50, "Should be 50 from mining reward"
    print("  ✅ Pass\n")
    
    # Test 3: Outgoing transaction
    print("Test 3: Outgoing transaction")
    bc.add_transaction({'sender': 'Alice', 'recipient': 'Bob', 'amount': 30})
    bc.mine_pending_transactions('Miner')
    
    alice_balance = bc.get_balance('Alice')
    bob_balance = bc.get_balance('Bob')
    miner_balance = bc.get_balance('Miner')
    
    print(f"  Alice: {alice_balance}")
    print(f"  Bob: {bob_balance}")
    print(f"  Miner: {miner_balance}")
    
    assert alice_balance == 20, "Alice should have 50-30=20"
    assert bob_balance == 30, "Bob should have 30"
    assert miner_balance == 50, "Miner should have 50"
    print("  ✅ Pass\n")
    
    # Test 4: Self-transfer (edge case)
    print("Test 4: Self-transfer")
    bc.add_transaction({'sender': 'Alice', 'recipient': 'Alice', 'amount': 10})
    bc.mine_pending_transactions('Miner')
    
    alice_balance = bc.get_balance('Alice')
    print(f"  Alice after self-transfer: {alice_balance}")
    assert alice_balance == 20, "Self-transfer should not change balance"
    print("  ✅ Pass\n")
    
    # Test 5: Total supply conservation
    print("Test 5: Money conservation")
    total = (bc.get_balance('Alice') + bc.get_balance('Bob') + 
             bc.get_balance('Miner'))
    blocks_mined = len(bc.chain) - 1
    expected = blocks_mined * bc.mining_reward
    
    print(f"  Total in circulation: {total}")
    print(f"  Expected: {expected} ({blocks_mined} blocks × 50 reward)")
    assert total == expected, "Money should be conserved"
    print("  ✅ Pass\n")
    
    print("=" * 50)
    print("All tests passed! ✅")

if __name__ == '__main__':
    test_get_balance()
