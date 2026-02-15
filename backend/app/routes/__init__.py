"""Routes package for API endpoints.

Contains:
- auth.py: Authentication endpoints (register, login)
- wallet.py: Wallet endpoints (balance, send)
- transactions.py: Transaction endpoints (history, details)
- blockchain.py: Blockchain endpoints (stats, info)
- admin.py: Admin endpoints (mint, faucet)
"""

from app.routes import auth
from app.routes import wallet
from app.routes import transactions
from app.routes import blockchain
from app.routes import admin

__all__ = ['auth', 'wallet', 'transactions', 'blockchain', 'admin']
