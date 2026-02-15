#!/usr/bin/env python3
"""
Admin address generator for CipherCash.

Generates admin wallet addresses and credentials, saves them to a secure file.
Usage: python generate_admin.py
"""

import sys
import os
from pathlib import Path
from datetime import datetime
import getpass  # For secure password input

# Add backend to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.blockchain.wallet import generate_keypair, get_address_from_public_key
from app.utils.validators import validate_address, validate_password
import json


def generate_admin_address(admin_name: str, password: str) -> dict:
    """
    Generate a complete admin wallet with keys and address.
    
    Args:
        admin_name: Name of the admin (for reference)
        password: Password to encrypt the private key
    
    Returns:
        dict: Admin wallet info with all credentials
    """
    
    print(f"\n🔐 Generating admin wallet for: {admin_name}")
    print("⏳ Generating ECDSA SECP256K1 keypair...")
    
    # Validate password strength
    is_valid, msg = validate_password(password)
    if not is_valid:
        raise ValueError(f"Password validation failed: {msg}")
    
    # Generate keypair (encrypted with password)
    private_key, public_key = generate_keypair(password=password)
    
    # Generate address from public key
    address = get_address_from_public_key(public_key)
    
    # Validate address format
    is_valid, msg = validate_address(address)
    if not is_valid:
        raise ValueError(f"Generated invalid address: {msg}")
    
    admin_info = {
        "name": admin_name,
        "address": address,
        "public_key": public_key,
        "encrypted_private_key": private_key,
        "password_hint": "CHANGE THIS! (e.g., First pet's name + birth year)",
        "created_at": datetime.now().isoformat(),
        "notes": "Keep this information secure! The password is needed to sign transactions."
    }
    
    print(f"✅ Admin wallet generated:")
    print(f"   Address: {address}")
    print(f"   Public Key: {public_key[:80]}...")
    
    return admin_info


def main():
    """Generate admin addresses and save to file."""
    
    print("\n" + "=" * 70)
    print("🪙 CIPHERCASH ADMIN ADDRESS GENERATOR")
    print("=" * 70)
    
    # Create admin list
    admins = []
    
    # Get number of admins
    num_admins = input("\n👥 How many admin accounts to create? (default: 2): ").strip()
    num_admins = int(num_admins) if num_admins else 2
    
    # Generate each admin
    for i in range(num_admins):
        admin_name = input(f"\n👤 Enter name for Admin {i+1} (e.g., 'Matt Smith'): ").strip()
        if not admin_name:
            admin_name = f"Admin {i+1}"
        
        # Get password from user (SECURE - hidden input)
        while True:
            password = getpass.getpass(f"🔒 Enter password for {admin_name} (min 8 chars, will be hidden): ")
            
            # Validate password
            is_valid, msg = validate_password(password)
            if not is_valid:
                print(f"❌ {msg}")
                continue
            
            confirm = getpass.getpass(f"🔒 Confirm password: ")
            if password != confirm:
                print("❌ Passwords don't match! Try again.")
                continue
            
            break
        
        # Generate admin wallet
        admin_info = generate_admin_address(admin_name, password)
        admins.append(admin_info)
    
    # Save to file
    output_file = Path("admin_wallets.json")
    
    print(f"\n💾 Saving admin wallets to {output_file}")
    
    # Don't save passwords in file (security!)
    saved_admins = []
    for admin in admins:
        saved_admin = admin.copy()
        saved_admin.pop('password', None)  # Remove password from saved file
        saved_admins.append(saved_admin)
    
    with open(output_file, "w") as f:
        json.dump(saved_admins, f, indent=2)
    
    # Set restrictive permissions (read-only for owner)
    os.chmod(output_file, 0o600)
    print(f"✅ File permissions set to 600 (owner only)")
    
    # Create .env update suggestion
    env_suggestion = "# Add these to your .env file:\n"
    for i, admin in enumerate(admins, 1):
        env_suggestion += f"ADMIN{i}_ADDRESS={admin['address']}\n"
    
    env_file = Path("ADMIN_ENV_UPDATE.txt")
    with open(env_file, "w") as f:
        f.write(env_suggestion)
    
    print(f"✅ Environment variable suggestions saved to {env_file}")
    
    # Create SQL update script
    sql_file = Path("ADMIN_SQL_UPDATE.sql")
    sql_content = "-- Run these SQL commands in Supabase to set admin privileges:\n\n"
    for admin in admins:
        sql_content += f"UPDATE users SET is_admin = TRUE WHERE address = '{admin['address']}';\n"
    
    with open(sql_file, "w") as f:
        f.write(sql_content)
    
    print(f"✅ SQL update script saved to {sql_file}")
    
    # Display summary
    print("\n" + "=" * 70)
    print("📋 ADMIN ADDRESSES GENERATED")
    print("=" * 70)
    
    for i, admin in enumerate(admins, 1):
        print(f"\n👤 Admin {i}: {admin['name']}")
        print(f"   Address:  {admin['address']}")
    
    print("\n" + "=" * 70)
    print("⚠️  SECURITY IMPORTANT!")
    print("=" * 70)
    print("""
✅ DO:
  • Store admin_wallets.json in a SECURE location (encrypted USB drive)
  • Use environment variables for addresses (.env)
  • Use a password manager for passwords
  • Back up admin credentials in SEPARATE secure locations
  • Write down password hints (but not passwords!)

❌ DON'T:
  • Commit admin_wallets.json to git
  • Share passwords via email/chat/text
  • Store passwords in plaintext anywhere
  • Store in public repositories
  • Email credentials to yourself
""")
    
    print("\n📝 Next steps:")
    print("  1. Add admin addresses to backend/.env from ADMIN_ENV_UPDATE.txt")
    print("  2. Run SQL commands from ADMIN_SQL_UPDATE.sql in Supabase")
    print("  3. Restart the API server")
    print("  4. Test admin login and mint function")
    print("\n✅ Done!")
    print("=" * 70)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n❌ Cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
