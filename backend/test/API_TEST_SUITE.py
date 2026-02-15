"""
CipherCash API Test Suite - Complete Feature Testing

Tests all API endpoints and features:
- Authentication (register, login, /me)
- Wallet operations (balance, send)
- Admin operations (mint, faucet)
- Blockchain operations (info, validate)
- Transaction history
- Recovery phrases

Run with: python test/API_TEST_SUITE.py
"""

import requests
import json
from datetime import datetime
import time

# Configuration
BASE_URL = "http://localhost:8000"
TIMEOUT = 30

# Test data
TEST_USER_EMAIL = f"test_{int(time.time())}@example.com"
TEST_USER_USERNAME = f"TestUser{int(time.time())}"
TEST_USER_PASSWORD = "SecurePassword123!"
ADMIN_EMAIL = "jr.vatsal@gmail.com"
ADMIN_PASSWORD = "Panda#0709"  # Update this!

# Color codes for output
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
RESET = "\033[0m"

class CipherCashTestSuite:
    def __init__(self):
        self.session = requests.Session()
        self.test_user_token = None
        self.test_user_address = None
        self.admin_token = None
        self.admin_address = None
        self.passed = 0
        self.failed = 0
        
    def log_test(self, name, status, details=""):
        """Log test result"""
        if status:
            print(f"{GREEN}✅ PASS{RESET}: {name}")
            self.passed += 1
        else:
            print(f"{RED}❌ FAIL{RESET}: {name}")
            if details:
                print(f"   {details}")
            self.failed += 1
    
    def print_section(self, title):
        """Print section header"""
        print(f"\n{BLUE}{'='*70}")
        print(f"{title}")
        print(f"{'='*70}{RESET}\n")
    
    def print_response(self, response, title="Response"):
        """Print formatted response"""
        print(f"{YELLOW}{title}:{RESET}")
        try:
            print(json.dumps(response.json(), indent=2))
        except:
            print(response.text)
        print()
    
    # ===== AUTHENTICATION TESTS =====
    
    def test_register_user(self):
        """Test user registration"""
        self.print_section("1. AUTHENTICATION - REGISTER USER")
        
        payload = {
            "email": TEST_USER_EMAIL,
            "username": TEST_USER_USERNAME,
            "password": TEST_USER_PASSWORD
        }
        
        try:
            response = self.session.post(
                f"{BASE_URL}/auth/register",
                json=payload,
                timeout=TIMEOUT
            )
            
            if response.status_code == 200:
                data = response.json()
                self.test_user_token = data.get("access_token")
                self.test_user_address = data.get("address")
                
                # Store recovery phrase
                recovery_phrase = data.get("recovery_phrase")
                print(f"{YELLOW}🔑 Recovery Phrase (SAVE THIS!): {RESET}")
                print(f"{recovery_phrase}\n")
                
                self.log_test(
                    "Register User",
                    True,
                    f"User: {TEST_USER_EMAIL}, Address: {self.test_user_address}"
                )
                self.print_response(response, "Registration Response")
                return True
            else:
                self.log_test("Register User", False, f"Status: {response.status_code}")
                self.print_response(response, "Error Response")
                return False
        except Exception as e:
            self.log_test("Register User", False, str(e))
            return False
    
    def test_login_user(self):
        """Test user login"""
        self.print_section("2. AUTHENTICATION - LOGIN USER")
        
        payload = {
            "email": TEST_USER_EMAIL,
            "password": TEST_USER_PASSWORD
        }
        
        try:
            response = self.session.post(
                f"{BASE_URL}/auth/login",
                json=payload,
                timeout=TIMEOUT
            )
            
            if response.status_code == 200:
                data = response.json()
                token = data.get("access_token")
                self.log_test(
                    "Login User",
                    True,
                    f"Token received for {TEST_USER_EMAIL}"
                )
                self.print_response(response, "Login Response")
                return True
            else:
                self.log_test("Login User", False, f"Status: {response.status_code}")
                self.print_response(response, "Error Response")
                return False
        except Exception as e:
            self.log_test("Login User", False, str(e))
            return False
    
    def test_get_current_user(self):
        """Test get current user info"""
        self.print_section("3. AUTHENTICATION - GET CURRENT USER")
        
        if not self.test_user_token:
            self.log_test("Get Current User", False, "No token available")
            return False
        
        headers = {"Authorization": f"Bearer {self.test_user_token}"}
        
        try:
            response = self.session.get(
                f"{BASE_URL}/auth/me",
                headers=headers,
                timeout=TIMEOUT
            )
            
            if response.status_code == 200:
                self.log_test("Get Current User", True)
                self.print_response(response, "Current User Info")
                return True
            else:
                self.log_test("Get Current User", False, f"Status: {response.status_code}")
                self.print_response(response, "Error Response")
                return False
        except Exception as e:
            self.log_test("Get Current User", False, str(e))
            return False
    
    # ===== WALLET TESTS =====
    
    def test_get_wallet_balance(self):
        """Test get wallet balance"""
        self.print_section("4. WALLET - GET BALANCE")
        
        if not self.test_user_token:
            self.log_test("Get Wallet Balance", False, "No token available")
            return False
        
        headers = {"Authorization": f"Bearer {self.test_user_token}"}
        
        try:
            response = self.session.get(
                f"{BASE_URL}/wallet/balance",
                headers=headers,
                timeout=TIMEOUT
            )
            
            if response.status_code == 200:
                data = response.json()
                balance = data.get("confirmed_balance", 0)
                self.log_test(
                    "Get Wallet Balance",
                    True,
                    f"Balance: {balance} CC"
                )
                self.print_response(response, "Wallet Balance")
                return True
            else:
                self.log_test("Get Wallet Balance", False, f"Status: {response.status_code}")
                self.print_response(response, "Error Response")
                return False
        except Exception as e:
            self.log_test("Get Wallet Balance", False, str(e))
            return False
    
    # ===== ADMIN TESTS =====
    
    def test_admin_login(self):
        """Test admin login"""
        self.print_section("5. ADMIN - LOGIN")
        
        payload = {
            "email": ADMIN_EMAIL,
            "password": ADMIN_PASSWORD
        }
        
        try:
            response = self.session.post(
                f"{BASE_URL}/auth/login",
                json=payload,
                timeout=TIMEOUT
            )
            
            if response.status_code == 200:
                data = response.json()
                self.admin_token = data.get("access_token")
                self.admin_address = data.get("address")
                self.log_test(
                    "Admin Login",
                    True,
                    f"Admin: {ADMIN_EMAIL}"
                )
                self.print_response(response, "Admin Login Response")
                return True
            else:
                self.log_test("Admin Login", False, f"Status: {response.status_code}")
                print(f"{YELLOW}Note: Update ADMIN_PASSWORD in the test file!{RESET}\n")
                return False
        except Exception as e:
            self.log_test("Admin Login", False, str(e))
            return False
    
    def test_admin_mint(self):
        """Test admin mint coins"""
        self.print_section("6. ADMIN - MINT COINS")
        
        if not self.admin_token or not self.test_user_address:
            self.log_test("Admin Mint", False, "Missing admin token or user address")
            return False
        
        headers = {"Authorization": f"Bearer {self.admin_token}"}
        payload = {
            "to_address": self.test_user_address,
            "amount": 10000,
            "password": ADMIN_PASSWORD,
            "reason": "Test mint"
        }
        
        try:
            response = self.session.post(
                f"{BASE_URL}/admin/mint",
                headers=headers,
                json=payload,
                timeout=TIMEOUT
            )
            
            if response.status_code == 200:
                self.log_test(
                    "Admin Mint",
                    True,
                    f"Minted 10,000 CC to {self.test_user_address[:20]}..."
                )
                self.print_response(response, "Mint Response")
                return True
            else:
                self.log_test("Admin Mint", False, f"Status: {response.status_code}")
                self.print_response(response, "Error Response")
                return False
        except Exception as e:
            self.log_test("Admin Mint", False, str(e))
            return False
    
    def test_admin_faucet(self):
        """Test admin faucet to give coins to user"""
        self.print_section("7. ADMIN - FAUCET (100 CC)")
        
        if not self.admin_token or not self.test_user_address:
            self.log_test("Admin Faucet", False, "Missing admin token or user address")
            return False
        
        headers = {"Authorization": f"Bearer {self.admin_token}"}
        payload = {
            "address": self.test_user_address
        }
        
        try:
            response = self.session.post(
                f"{BASE_URL}/admin/faucet",
                headers=headers,
                json=payload,
                timeout=TIMEOUT
            )
            
            if response.status_code == 200:
                self.log_test(
                    "Admin Faucet",
                    True,
                    f"Sent 100 CC to {self.test_user_address[:20]}..."
                )
                self.print_response(response, "Faucet Response")
                return True
            elif response.status_code == 400:
                try:
                    data = response.json()
                    detail = data.get("detail", "")
                except Exception:
                    detail = ""
                if "already has" in detail.lower():
                    self.log_test(
                        "Admin Faucet",
                        True,
                        "Skipped: address already funded"
                    )
                    self.print_response(response, "Faucet Response")
                    return True
            else:
                self.log_test("Admin Faucet", False, f"Status: {response.status_code}")
                self.print_response(response, "Error Response")
                return False
        except Exception as e:
            self.log_test("Admin Faucet", False, str(e))
            return False
    
    # ===== BLOCKCHAIN TESTS =====
    
    def test_get_blockchain_info(self):
        """Test get blockchain info"""
        self.print_section("8. BLOCKCHAIN - GET INFO")
        
        try:
            response = self.session.get(
                f"{BASE_URL}/blockchain/info",
                timeout=TIMEOUT
            )
            
            if response.status_code == 200:
                data = response.json()
                blocks = data.get("chain_length", 0)
                transactions = data.get("total_transactions", 0)
                self.log_test(
                    "Get Blockchain Info",
                    True,
                    f"Blocks: {blocks}, Transactions: {transactions}"
                )
                self.print_response(response, "Blockchain Info")
                return True
            else:
                self.log_test("Get Blockchain Info", False, f"Status: {response.status_code}")
                self.print_response(response, "Error Response")
                return False
        except Exception as e:
            self.log_test("Get Blockchain Info", False, str(e))
            return False
    
    def test_validate_blockchain(self):
        """Test validate blockchain"""
        self.print_section("9. BLOCKCHAIN - VALIDATE")
        
        try:
            response = self.session.get(
                f"{BASE_URL}/blockchain/validate",
                timeout=TIMEOUT
            )
            
            if response.status_code == 200:
                data = response.json()
                is_valid = data.get("valid", False)
                self.log_test(
                    "Validate Blockchain",
                    is_valid,
                    f"Chain Valid: {is_valid}"
                )
                self.print_response(response, "Validation Result")
                return is_valid
            else:
                self.log_test("Validate Blockchain", False, f"Status: {response.status_code}")
                self.print_response(response, "Error Response")
                return False
        except Exception as e:
            self.log_test("Validate Blockchain", False, str(e))
            return False
    
    # ===== TRANSACTION TESTS =====
    
    def test_send_transaction(self):
        """Test send transaction"""
        self.print_section("10. TRANSACTIONS - SEND COINS")
        
        if not self.test_user_token or not self.admin_address:
            self.log_test("Send Transaction", False, "Missing token or admin address")
            return False
        
        headers = {"Authorization": f"Bearer {self.test_user_token}"}
        payload = {
            "to_address": self.admin_address,
            "amount": 100,
            "password": TEST_USER_PASSWORD,
            "memo": "Test transaction"
        }
        
        try:
            response = self.session.post(
                f"{BASE_URL}/wallet/send",
                headers=headers,
                json=payload,
                timeout=TIMEOUT
            )
            
            if response.status_code in [200, 201]:
                self.log_test(
                    "Send Transaction",
                    True,
                    f"Sent 100 CC to {self.admin_address[:20]}..."
                )
                self.print_response(response, "Transaction Response")
                return True
            else:
                self.log_test("Send Transaction", False, f"Status: {response.status_code}")
                self.print_response(response, "Error Response")
                return False
        except Exception as e:
            self.log_test("Send Transaction", False, str(e))
            return False
    
    def test_get_transaction_history(self):
        """Test get transaction history"""
        self.print_section("11. TRANSACTIONS - HISTORY")
        
        if not self.test_user_token:
            self.log_test("Get Transaction History", False, "No token available")
            return False
        
        headers = {"Authorization": f"Bearer {self.test_user_token}"}
        
        try:
            response = self.session.get(
                f"{BASE_URL}/transactions/history",
                headers=headers,
                timeout=TIMEOUT
            )
            
            if response.status_code == 200:
                data = response.json()
                transactions = data.get("transactions", [])
                self.log_test(
                    "Get Transaction History",
                    True,
                    f"Found {len(transactions)} transactions"
                )
                self.print_response(response, "Transaction History")
                return True
            else:
                self.log_test("Get Transaction History", False, f"Status: {response.status_code}")
                self.print_response(response, "Error Response")
                return False
        except Exception as e:
            self.log_test("Get Transaction History", False, str(e))
            return False
    
    def test_get_balance_after_faucet(self):
        """Test balance after receiving coins"""
        self.print_section("12. WALLET - VERIFY FINAL BALANCE")
        
        if not self.test_user_token:
            self.log_test("Verify Final Balance", False, "No token available")
            return False
        
        headers = {"Authorization": f"Bearer {self.test_user_token}"}
        
        try:
            response = self.session.get(
                f"{BASE_URL}/wallet/balance",
                headers=headers,
                timeout=TIMEOUT
            )
            
            if response.status_code == 200:
                data = response.json()
                balance = data.get("confirmed_balance", 0)
                
                # Should have coins from mint and faucet
                success = balance > 0
                self.log_test(
                    "Verify Final Balance",
                    success,
                    f"Final Balance: {balance} CC"
                )
                self.print_response(response, "Final Balance")
                return success
            else:
                self.log_test("Verify Final Balance", False, f"Status: {response.status_code}")
                return False
        except Exception as e:
            self.log_test("Verify Final Balance", False, str(e))
            return False
    
    # ===== SUMMARY =====
    
    def print_summary(self):
        """Print test summary"""
        self.print_section("TEST SUMMARY")
        
        total = self.passed + self.failed
        percentage = (self.passed / total * 100) if total > 0 else 0
        
        print(f"{GREEN}✅ Passed: {self.passed}{RESET}")
        print(f"{RED}❌ Failed: {self.failed}{RESET}")
        print(f"{BLUE}📊 Total: {total}{RESET}")
        print(f"{YELLOW}📈 Success Rate: {percentage:.1f}%{RESET}\n")
        
        if self.failed == 0:
            print(f"{GREEN}🎉 ALL TESTS PASSED!{RESET}\n")
        else:
            print(f"{RED}⚠️  SOME TESTS FAILED - CHECK OUTPUT ABOVE{RESET}\n")
    
    # ===== RUN ALL TESTS =====
    
    def run_all_tests(self):
        """Run complete test suite"""
        print(f"\n{BLUE}{'='*70}")
        print("🪙 CIPHERCASH API TEST SUITE")
        print(f"{'='*70}{RESET}\n")
        print(f"Base URL: {BASE_URL}")
        print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        
        # Authentication tests
        self.test_register_user()
        self.test_login_user()
        self.test_get_current_user()
        
        # Wallet tests
        self.test_get_wallet_balance()
        
        # Admin tests
        self.test_admin_login()
        self.test_admin_faucet()
        self.test_admin_mint()
        
        # Blockchain tests
        self.test_get_blockchain_info()
        self.test_validate_blockchain()
        
        # Transaction tests
        self.test_send_transaction()
        self.test_get_transaction_history()
        self.test_get_balance_after_faucet()
        
        # Print summary
        self.print_summary()


if __name__ == "__main__":
    # ⚠️ IMPORTANT: Update ADMIN_PASSWORD before running!
    if ADMIN_PASSWORD == "YOUR_ACTUAL_PASSWORD":
        print(f"{RED}❌ ERROR: Update ADMIN_PASSWORD in the test file!{RESET}\n")
        print("Edit line ~31 in API_TEST_SUITE.py and set your admin password.\n")
        exit(1)
    
    suite = CipherCashTestSuite()
    suite.run_all_tests()
