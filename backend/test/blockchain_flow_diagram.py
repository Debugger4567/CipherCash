"""
Visual Blockchain Flow Diagram

ASCII art showing how the blockchain operates from start to finish.
"""

BLOCKCHAIN_FLOW = r"""
═══════════════════════════════════════════════════════════════════════════════
                         CIPHERCASH BLOCKCHAIN FLOW
═══════════════════════════════════════════════════════════════════════════════

┌─────────────────────────────────────────────────────────────────────────────┐
│  STEP 1: INITIALIZATION                                                     │
└─────────────────────────────────────────────────────────────────────────────┘

    Blockchain(difficulty=4, mining_reward=50)
              ↓
    ┌─────────────────┐
    │  Genesis Block  │
    │  Index: 0       │
    │  Previous: "0"  │
    │  Txs: []        │
    │  Hash: 0abc...  │
    └─────────────────┘


┌─────────────────────────────────────────────────────────────────────────────┐
│  STEP 2: TRANSACTION CREATION                                               │
└─────────────────────────────────────────────────────────────────────────────┘

    User creates transaction:
    ┌──────────────────────────────┐
    │ sender: "Alice"              │
    │ recipient: "Bob"             │
    │ amount: 50                   │
    └──────────────────────────────┘
              ↓
    add_transaction() validates:
    ✓ Required fields present
    ✓ Correct types
    ✓ Valid values
              ↓
    ┌──────────────────────────────┐
    │  Pending Transactions Pool   │
    │  (Mempool)                   │
    │  ├─ Alice → Bob: 50          │
    │  ├─ Charlie → Dave: 25       │
    │  └─ Bob → Eve: 10            │
    └──────────────────────────────┘


┌─────────────────────────────────────────────────────────────────────────────┐
│  STEP 3: MINING PROCESS                                                     │
└─────────────────────────────────────────────────────────────────────────────┘

    mine_pending_transactions("Miner")
              ↓
    1. Bundle transactions + Create reward tx
    ┌──────────────────────────────┐
    │ Block Transactions:          │
    │ ├─ Alice → Bob: 50           │
    │ ├─ Charlie → Dave: 25        │
    │ ├─ Bob → Eve: 10             │
    │ └─ SYSTEM → Miner: 50 ★      │
    └──────────────────────────────┘
              ↓
    2. Build block structure
    ┌──────────────────────────────┐
    │ index: 1                     │
    │ timestamp: 1234567890.5      │
    │ transactions: [...]          │
    │ previous_hash: 0abc...       │
    │ nonce: 0                     │
    └──────────────────────────────┘
              ↓
    3. Proof-of-Work (mine_block)
    
    nonce=0 → hash=a7f3... ❌ (no leading zeros)
    nonce=1 → hash=d9e2... ❌
    nonce=2 → hash=f1c4... ❌
    ...
    nonce=54821 → hash=0000abc... ✅ (4 leading zeros!)
              ↓
    4. Add to chain
    ┌──────────────────────────────┐
    │  Block #1 (MINED)            │
    │  Hash: 0000abc...            │
    │  Previous: 0abc...           │
    │  Nonce: 54821                │
    │  Txs: 4                      │
    └──────────────────────────────┘
              ↓
    5. Clear pending pool
    Pending Transactions = []


┌─────────────────────────────────────────────────────────────────────────────┐
│  STEP 4: BLOCKCHAIN STATE                                                   │
└─────────────────────────────────────────────────────────────────────────────┘

    Chain Structure:
    
    ┌─────────────────┐
    │  Genesis Block  │
    │  Index: 0       │
    │  Hash: 0abc...  │
    └────────┬────────┘
             │ previous_hash
             ↓
    ┌─────────────────┐
    │    Block #1     │
    │  Hash: 0000de...│
    └────────┬────────┘
             │ previous_hash
             ↓
    ┌─────────────────┐
    │    Block #2     │
    │  Hash: 0000fg...│
    └────────┬────────┘
             │ previous_hash
             ↓
           ...


┌─────────────────────────────────────────────────────────────────────────────┐
│  STEP 5: BALANCE CALCULATION                                                │
└─────────────────────────────────────────────────────────────────────────────┘

    get_balance("Alice")
              ↓
    Scan entire chain:
    
    Block #0: (no transactions)
    
    Block #1:
      Alice → Bob: 50      ← Alice sent (-50)
      SYSTEM → Alice: 50   ← Alice received (+50)
      
    Block #2:
      Alice → Charlie: 20  ← Alice sent (-20)
      Bob → Alice: 10      ← Alice received (+10)
              ↓
    Balance = (+50 - 50) + (+10 - 20) = -10
    
    (Negative balance = invalid state, needs validation)


┌─────────────────────────────────────────────────────────────────────────────┐
│  STEP 6: TRANSACTION COUNT                                                  │
└─────────────────────────────────────────────────────────────────────────────┘

    get_transaction_count("Alice")
              ↓
    Count OUTGOING transactions:
    
    Block #0: 0 from Alice
    Block #1: 1 from Alice (Alice → Bob)
    Block #2: 1 from Alice (Alice → Charlie)
              ↓
    Transaction count = 2
    Next nonce should be = 2


┌─────────────────────────────────────────────────────────────────────────────┐
│  STEP 7: CHAIN VALIDATION                                                   │
└─────────────────────────────────────────────────────────────────────────────┘

    is_chain_valid()
              ↓
    For each block (skip genesis):
    
    ┌──────────────────────────────┐
    │  CHECK 1: Hash Correctness   │
    │  Recalculate hash            │
    │  Compare with stored hash    │
    │  ✓ Match → Valid             │
    └──────────────────────────────┘
              ↓
    ┌──────────────────────────────┐
    │  CHECK 2: Chain Linkage      │
    │  block[i].previous_hash      │
    │  == block[i-1].hash          │
    │  ✓ Match → Valid             │
    └──────────────────────────────┘
              ↓
    ┌──────────────────────────────┐
    │  CHECK 3: Difficulty         │
    │  hash.startswith('0000')     │
    │  ✓ Has 4 zeros → Valid       │
    └──────────────────────────────┘
              ↓
    Result: ✅ VALID or ❌ INVALID


┌─────────────────────────────────────────────────────────────────────────────┐
│  STEP 8: TAMPERING DETECTION                                                │
└─────────────────────────────────────────────────────────────────────────────┘

    Original:
    ┌─────────────────┐
    │    Block #2     │
    │  amount: 50     │
    │  hash: 0000abc  │
    └─────────────────┘
              ↓
    🔴 ATTACKER modifies amount: 50 → 0.01
              ↓
    ┌─────────────────┐
    │    Block #2     │
    │  amount: 0.01   │◄── Changed!
    │  hash: 0000abc  │◄── Not updated
    └─────────────────┘
              ↓
    is_chain_valid()
              ↓
    Recalculated hash: 0000xyz... (different!)
    Stored hash:       0000abc...
              ↓
    ❌ HASH MISMATCH DETECTED!
    Tampering caught!


┌─────────────────────────────────────────────────────────────────────────────┐
│  COMPLETE TRANSACTION LIFECYCLE                                             │
└─────────────────────────────────────────────────────────────────────────────┘

    ╔═══════════════╗
    ║  CREATED      ║  Transaction object in memory
    ╚═══════╤═══════╝
            │ add_transaction()
            ↓
    ╔═══════════════╗
    ║  PENDING      ║  In mempool, waiting
    ╚═══════╤═══════╝  Can still be removed
            │ mine_pending_transactions()
            ↓
    ╔═══════════════╗
    ║  MINING       ║  In candidate block
    ╚═══════╤═══════╝  Proof-of-work in progress
            │ Block mined successfully
            ↓
    ╔═══════════════╗
    ║  CONFIRMED    ║  In blockchain
    ╚═══════╤═══════╝  IMMUTABLE (permanent)
            │ More blocks added
            ↓
    ╔═══════════════╗
    ║  DEEP CONFIRM ║  Multiple confirmations
    ╚═══════════════╝  Extremely secure


┌─────────────────────────────────────────────────────────────────────────────┐
│  SECURITY MODEL                                                             │
└─────────────────────────────────────────────────────────────────────────────┘

    Attack: Modify Block #1000
              ↓
    ┌──────────────────────────────┐
    │ Must re-mine block #1000     │◄── Find new nonce (expensive)
    └──────────────┬───────────────┘
                   ↓
    ┌──────────────────────────────┐
    │ Block #1001 now points to    │
    │ wrong hash!                  │
    └──────────────┬───────────────┘
                   ↓
    ┌──────────────────────────────┐
    │ Must re-mine block #1001     │◄── More work
    └──────────────┬───────────────┘
                   ↓
    ┌──────────────────────────────┐
    │ Must re-mine ALL subsequent  │◄── Exponentially expensive!
    │ blocks up to current height  │
    └──────────────┬───────────────┘
                   ↓
    ┌──────────────────────────────┐
    │ Meanwhile, network adds      │◄── Attacker falls behind
    │ new blocks faster            │
    └──────────────┬───────────────┘
                   ↓
            ❌ ATTACK FAILS
            (Unless 51% hash power)


═══════════════════════════════════════════════════════════════════════════════
                            KEY TAKEAWAYS
═══════════════════════════════════════════════════════════════════════════════

1. IMMUTABILITY: Changing data changes hash → tampering detected
2. CONSENSUS: Proof-of-work ensures agreement on block validity
3. TRANSPARENCY: Anyone can verify the entire chain
4. SECURITY: Computational cost prevents rewriting history
5. INCENTIVES: Mining rewards encourage honest participation

═══════════════════════════════════════════════════════════════════════════════
"""

if __name__ == '__main__':
    print(BLOCKCHAIN_FLOW)
