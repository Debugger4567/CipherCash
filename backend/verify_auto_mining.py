#!/usr/bin/env python3
"""
Verification script for CipherCash auto-mining implementation
Run this to verify all changes are working correctly
"""

import sys
sys.path.insert(0, '/app')

from app.blockchain.blockchain import Blockchain, SYSTEM_MINER
from app.blockchain.transaction import Transaction
from app.blockchain.wallet import generate_keypair, get_address_from_public_key

def test_auto_mining():
    """Test 1: Auto-mining enabled (default)"""
    print("\n" + "="*60)
    print("TEST 1: Auto-Mining Enabled (Default)")
    print("="*60)
    
    blockchain = Blockchain(difficulty=2, mining_reward=50, auto_mine=True)
    
    # Create wallets
    alice_priv, alice_pub = generate_keypair(password="alice_pass")
    alice_addr = get_address_from_public_key(alice_pub)
    
    bob_priv, bob_pub = generate_keypair(password="bob_pass")
    bob_addr = get_address_from_public_key(bob_pub)
    
    # Create transaction
    tx = Transaction(alice_addr, bob_addr, 10.0, nonce=0)
    tx.sign(alice_priv, password="alice_pass")
    tx.public_key = alice_pub
    
    # Add transaction (should auto-mine)
    print(f"Adding transaction to mempool...")
    print(f"  From: {alice_addr[:8]}...")
    print(f"  To: {bob_addr[:8]}...")
    print(f"  Amount: 10.0 CC")
    
    result = blockchain.add_transaction(tx.to_dict())
    
    if result is not None:
        print(f"\n✅ PASS: Auto-mining worked!")
        print(f"   Block #{result['index']} created")
        print(f"   Block hash: {result['hash'][:16]}...")
        print(f"   Transactions in block: {len(result['transactions'])}")
        
        # Check mempool is clear
        if len(blockchain.pending_transactions) == 0:
            print(f"   Mempool cleared: ✅")
        else:
            print(f"   Mempool NOT cleared: ❌")
            return False
    else:
        print(f"\n❌ FAIL: Auto-mining didn't trigger")
        return False
    
    return True


def test_manual_mining():
    """Test 2: Manual mining with auto_mine=False"""
    print("\n" + "="*60)
    print("TEST 2: Manual Mining (auto_mine=False)")
    print("="*60)
    
    blockchain = Blockchain(difficulty=2, mining_reward=50, auto_mine=False)
    
    # Create wallets
    alice_priv, alice_pub = generate_keypair(password="alice_pass")
    alice_addr = get_address_from_public_key(alice_pub)
    
    bob_priv, bob_pub = generate_keypair(password="bob_pass")
    bob_addr = get_address_from_public_key(bob_pub)
    
    # Add multiple transactions
    print(f"Adding 3 transactions without auto-mining...")
    for i in range(3):
        tx = Transaction(alice_addr, bob_addr, float(10 + i), nonce=i)
        tx.sign(alice_priv, password="alice_pass")
        tx.public_key = alice_pub
        
        result = blockchain.add_transaction(tx.to_dict())
        
        if result is not None:
            print(f"  ❌ Unexpected: Got block back (auto_mine should be False)")
            return False
        
        print(f"  Transaction {i+1} queued")
    
    # Check mempool has 3 transactions
    if len(blockchain.pending_transactions) != 3:
        print(f"\n❌ FAIL: Expected 3 pending transactions, got {len(blockchain.pending_transactions)}")
        return False
    
    print(f"\nMempool has {len(blockchain.pending_transactions)} transactions ✅")
    
    # Now manually mine
    print(f"Manually mining all pending transactions...")
    block = blockchain.manual_mine()
    
    if block is None:
        print(f"❌ FAIL: manual_mine() returned None")
        return False
    
    print(f"\n✅ PASS: Manual mining worked!")
    print(f"   Block #{block['index']} created")
    print(f"   Contains {len(block['transactions'])} transactions (3 user + 1 reward)")
    
    # Check mempool is cleared
    if len(blockchain.pending_transactions) == 0:
        print(f"   Mempool cleared: ✅")
    else:
        print(f"   Mempool NOT cleared: ❌")
        return False
    
    return True


def test_system_miner_constant():
    """Test 3: SYSTEM_MINER constant exists"""
    print("\n" + "="*60)
    print("TEST 3: SYSTEM_MINER Constant")
    print("="*60)
    
    print(f"SYSTEM_MINER = {SYSTEM_MINER}")
    
    if SYSTEM_MINER == "CC_SYSTEM_MINER_AUTO":
        print(f"✅ PASS: Correct constant value")
        return True
    else:
        print(f"❌ FAIL: Unexpected constant value")
        return False


def test_re_entrancy_guard():
    """Test 4: Re-entrancy prevention"""
    print("\n" + "="*60)
    print("TEST 4: Re-entrancy Guard")
    print("="*60)
    
    blockchain = Blockchain(difficulty=2, auto_mine=True)
    
    # Manually set mining flag
    blockchain._is_mining = True
    
    # Try to trigger auto-mine
    result = blockchain._trigger_auto_mine()
    
    if result is None:
        print(f"✅ PASS: Re-entrancy prevented (returned None)")
        return True
    else:
        print(f"❌ FAIL: Re-entrancy not prevented")
        return False


def test_empty_mempool_guard():
    """Test 5: Empty mempool guard"""
    print("\n" + "="*60)
    print("TEST 5: Empty Mempool Guard")
    print("="*60)
    
    blockchain = Blockchain(difficulty=2, auto_mine=False)
    
    # Try to mine with no transactions
    try:
        blockchain.manual_mine()
        print(f"❌ FAIL: Should have raised ValueError")
        return False
    except ValueError as e:
        if "no pending transactions" in str(e):
            print(f"✅ PASS: Empty mempool guard works")
            print(f"   Error message: {e}")
            return True
        else:
            print(f"❌ FAIL: Wrong error message: {e}")
            return False


def test_chain_validity():
    """Test 6: Chain remains valid after auto-mining"""
    print("\n" + "="*60)
    print("TEST 6: Chain Validity After Auto-Mining")
    print("="*60)
    
    blockchain = Blockchain(difficulty=2, mining_reward=50, auto_mine=True)
    
    # Add a transaction to create Block 1
    alice_priv, alice_pub = generate_keypair(password="alice_pass")
    alice_addr = get_address_from_public_key(alice_pub)
    bob_priv, bob_pub = generate_keypair(password="bob_pass")
    bob_addr = get_address_from_public_key(bob_pub)
    
    tx = Transaction(alice_addr, bob_addr, 10.0, nonce=0)
    tx.sign(alice_priv, password="alice_pass")
    tx.public_key = alice_pub
    
    blockchain.add_transaction(tx.to_dict())
    
    # Validate chain
    is_valid, error = blockchain.is_chain_valid()
    
    if is_valid:
        print(f"✅ PASS: Chain is valid after auto-mining")
        print(f"   Chain length: {len(blockchain.chain)}")
        return True
    else:
        print(f"❌ FAIL: Chain validation failed")
        print(f"   Error: {error}")
        return False


def main():
    """Run all tests"""
    print("\n")
    print("╔" + "="*58 + "╗")
    print("║" + " "*58 + "║")
    print("║" + "  CipherCash Auto-Mining Implementation Verification".center(58) + "║")
    print("║" + " "*58 + "║")
    print("╚" + "="*58 + "╝")
    
    tests = [
        ("SYSTEM_MINER Constant", test_system_miner_constant),
        ("Auto-Mining Enabled", test_auto_mining),
        ("Manual Mining (auto_mine=False)", test_manual_mining),
        ("Re-entrancy Guard", test_re_entrancy_guard),
        ("Empty Mempool Guard", test_empty_mempool_guard),
        ("Chain Validity", test_chain_validity),
    ]
    
    results = []
    
    for name, test_func in tests:
        try:
            passed = test_func()
            results.append((name, passed))
        except Exception as e:
            print(f"\n❌ EXCEPTION in {name}:")
            print(f"   {type(e).__name__}: {e}")
            import traceback
            traceback.print_exc()
            results.append((name, False))
    
    # Summary
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    
    passed_count = sum(1 for _, passed in results if passed)
    total_count = len(results)
    
    for name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status}: {name}")
    
    print("\n" + "="*60)
    print(f"Results: {passed_count}/{total_count} tests passed")
    print("="*60)
    
    if passed_count == total_count:
        print("\n🎉 ALL TESTS PASSED! Auto-mining implementation is working correctly!")
        return 0
    else:
        print(f"\n⚠️  {total_count - passed_count} test(s) failed. Check the output above.")
        return 1


if __name__ == '__main__':
    sys.exit(main())
