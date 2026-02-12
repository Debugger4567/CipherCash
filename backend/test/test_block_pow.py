"""
Simple block mining + tamper test.

Run: python test_block_pow.py
"""

import os
import sys
import time

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.append(os.path.join(ROOT_DIR, "app", "blockchain"))
sys.path.append(ROOT_DIR)

from block import Block
from transaction import Transaction


def mine_block(block, difficulty):
    target = "0" * difficulty
    nonce = 0
    while True:
        block_hash = block.compute_hash(nonce)
        if block_hash.startswith(target):
            block.nonce = nonce
            block.hash = block_hash
            return block_hash
        nonce += 1


def validate_block(block, difficulty):
    expected_hash = block.compute_hash(block.nonce)
    if expected_hash != block.hash:
        return False, "hash mismatch (data tampered or wrong nonce)"
    if not block.hash.startswith("0" * difficulty):
        return False, "insufficient proof-of-work"
    return True, None


def main():
    difficulty = 3

    tx1 = Transaction("Alice", "Bob", 5.0, nonce=0)
    tx2 = Transaction("Bob", "Charlie", 2.5, nonce=0)

    block = Block(
        index=1,
        timestamp=time.time(),
        transactions=(tx1, tx2),
        previous_hash="genesis",
    )

    print("Created block:", block)

    print("Mining...")
    mine_block(block, difficulty)
    print("Mined block:", block)

    is_valid, error = validate_block(block, difficulty)
    print("Validation:", "OK" if is_valid else f"FAIL: {error}")

    print("Tampering with a transaction amount...")
    tx1.amount = 500.0

    is_valid, error = validate_block(block, difficulty)
    print("Validation after tamper:", "OK" if is_valid else f"FAIL: {error}")


if __name__ == "__main__":
    main()
