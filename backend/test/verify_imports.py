#!/usr/bin/env python3
"""
Quick verification script to check all imports work correctly.
Run this to verify the backend is properly configured before starting the server.
"""

import sys
import os

# Add backend to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("🔍 Verifying imports...\n")

errors = []

# Test 1: Models
try:
    from app.models import User, schemas
    print("✅ Models: User, schemas")
except Exception as e:
    errors.append(f"❌ Models: {e}")
    print(f"❌ Models: {e}")

# Test 2: Repositories
try:
    from app.repositories import user_repository
    print("✅ Repositories: user_repository")
except Exception as e:
    errors.append(f"❌ Repositories: {e}")
    print(f"❌ Repositories: {e}")

# Test 3: Services
try:
    from app.services import auth_service, transaction_service
    print("✅ Services: auth_service, transaction_service")
except Exception as e:
    errors.append(f"❌ Services: {e}")
    print(f"❌ Services: {e}")

# Test 4: Utils
try:
    from app.utils import jwt_handler, validators
    print("✅ Utils: jwt_handler, validators")
except Exception as e:
    errors.append(f"❌ Utils: {e}")
    print(f"❌ Utils: {e}")

# Test 5: Routes
try:
    from app.routes import auth, wallet, transactions, blockchain, admin
    print("✅ Routes: auth, wallet, transactions, blockchain, admin")
except Exception as e:
    errors.append(f"❌ Routes: {e}")
    print(f"❌ Routes: {e}")

# Test 6: Blockchain
try:
    from app.blockchain.blockchain import Blockchain
    from app.blockchain.transaction import Transaction
    from app.blockchain.block import Block
    from app.blockchain.wallet import generate_keypair
    print("✅ Blockchain: Blockchain, Transaction, Block, wallet")
except Exception as e:
    errors.append(f"❌ Blockchain: {e}")
    print(f"❌ Blockchain: {e}")

# Test 7: Database
try:
    from app.database.database import check_database
    from app.database.block_repository import get_blockchain_stats
    print("✅ Database: database, block_repository")
except Exception as e:
    errors.append(f"❌ Database: {e}")
    print(f"❌ Database: {e}")

# Test 8: Main app
try:
    from app.main import app
    print("✅ Main: FastAPI app")
except Exception as e:
    errors.append(f"❌ Main: {e}")
    print(f"❌ Main: {e}")

print("\n" + "=" * 60)

if errors:
    print(f"❌ FAILED: {len(errors)} import error(s)")
    print("\nErrors:")
    for error in errors:
        print(f"  {error}")
    sys.exit(1)
else:
    print("✅ SUCCESS: All imports working correctly!")
    print("\n🚀 Ready to start the server:")
    print("   uvicorn app.main:app --reload")
    sys.exit(0)
