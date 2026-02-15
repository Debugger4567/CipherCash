"""
Transaction receipt generator for CipherCash.

Generates formatted, printable receipts for transactions.
"""

from datetime import datetime
from typing import Dict, Any, Optional


def generate_receipt(transaction: Dict[str, Any], user_info: Optional[Dict[str, Any]] = None) -> str:
    """
    Generate a formatted ASCII receipt for a transaction.
    
    Args:
        transaction: Transaction dictionary with keys:
            - from_address: Sender address
            - to_address: Recipient address
            - amount: Amount sent
            - tx_hash: Transaction hash
            - status: Transaction status (pending/confirmed)
            - timestamp: Transaction timestamp (unix or ISO format)
        user_info: Optional user info dictionary with:
            - username: Username
            - email: Email address
    
    Returns:
        str: Formatted ASCII receipt
    
    Example:
        receipt = generate_receipt({
            'from_address': 'CC_ABC123...',
            'to_address': 'CC_DEF456...',
            'amount': 100,
            'tx_hash': 'abc123def456...',
            'status': 'confirmed',
            'timestamp': 1707000000
        })
        print(receipt)
    """
    
    # Parse timestamp
    try:
        if isinstance(transaction['timestamp'], (int, float)):
            time_str = datetime.fromtimestamp(transaction['timestamp']).strftime('%Y-%m-%d %H:%M:%S')
        else:
            time_str = str(transaction['timestamp'])
    except (KeyError, ValueError, TypeError):
        time_str = "N/A"
    
    # Parse addresses (show first 20 chars + ellipsis)
    from_addr = transaction.get('from_address', 'Unknown')[:30]
    to_addr = transaction.get('to_address', 'Unknown')[:30]
    amount = transaction.get('amount', 0)
    tx_hash = transaction.get('tx_hash', 'N/A')[:35]
    status = transaction.get('status', 'unknown').upper()
    
    # Status emoji
    status_emoji = {
        'CONFIRMED': '✅',
        'PENDING': '⏳',
        'FAILED': '❌'
    }.get(status, '❓')
    
    # Build user info line if provided
    user_line = ""
    if user_info:
        username = user_info.get('username', 'Unknown')
        user_line = f"║ User: {username}\n"
    
    # Build receipt
    receipt = f"""
╔════════════════════════════════════════════════╗
║           🪙 CIPHERCASH RECEIPT 🪙            ║
╠════════════════════════════════════════════════╣
{user_line}║ From: {from_addr:<35} │
║ To:   {to_addr:<35} │
║ Amount: {amount} CC
║
║ Hash: {tx_hash}...
║ Status: {status_emoji} {status:<37}
║ Time: {time_str}
╚════════════════════════════════════════════════╝
"""
    
    return receipt


def generate_summary_receipt(transactions: list, total_amount: float, user_info: Optional[Dict] = None) -> str:
    """
    Generate a summary receipt for multiple transactions.
    
    Args:
        transactions: List of transaction dictionaries
        total_amount: Total amount transferred
        user_info: Optional user info
    
    Returns:
        str: Formatted summary receipt
    """
    
    user_line = ""
    if user_info:
        username = user_info.get('username', 'Unknown')
        user_line = f"║ User: {username}\n"
    
    # Count statuses
    confirmed = sum(1 for t in transactions if t.get('status') == 'confirmed')
    pending = sum(1 for t in transactions if t.get('status') == 'pending')
    failed = sum(1 for t in transactions if t.get('status') == 'failed')
    
    receipt = f"""
╔════════════════════════════════════════════════╗
║        📊 TRANSACTION SUMMARY 📊              ║
╠════════════════════════════════════════════════╣
{user_line}║ Total Transactions: {len(transactions)}
║ Total Amount: {total_amount} CC
║
║ Status Breakdown:
║   ✅ Confirmed:  {confirmed}
║   ⏳ Pending:    {pending}
║   ❌ Failed:     {failed}
║
║ Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
╚════════════════════════════════════════════════╝
"""
    
    return receipt


if __name__ == "__main__":
    # Test receipt generation
    test_transaction = {
        'from_address': 'CC_ABC123DEF456GHI789JKL012MNO345PQR678',
        'to_address': 'CC_XYZ987VWU654TSR321QPN876MLK543IHG210',
        'amount': 50.5,
        'tx_hash': 'abc123def456ghi789jkl012mno345pqr678stu',
        'status': 'confirmed',
        'timestamp': datetime.now().timestamp()
    }
    
    test_user = {
        'username': 'john_doe',
        'email': 'john@example.com'
    }
    
    print(generate_receipt(test_transaction, test_user))
    
    # Test summary
    transactions = [test_transaction] * 3
    print(generate_summary_receipt(transactions, 151.5, test_user))
