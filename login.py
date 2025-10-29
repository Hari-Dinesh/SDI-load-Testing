import requests
import logging
from typing import Optional, Dict

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s: %(message)s")

class LoginManager:
    def __init__(self, base_url: str = "https://testapi.advanzinnovation.com"):
        self.base_url = base_url
        self.token = None
        self.session = requests.Session()
        
        # Default login credentials - can be overridden
        self.login_credentials = {
            "emailId": "superadmin@gmail.com",
            "password": "Ai_@12345678"
        }

    def set_credentials(self, email: str, password: str):
        """Set custom login credentials"""
        self.login_credentials = {
            "emailId": email,
            "password": password
        }

    def get_headers(self) -> Dict[str, str]:
        """Get authorization headers"""
        if not self.token:
            raise ValueError("Not logged in. Call login() first.")
        
        return {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json"
        }

    def login(self) -> bool:
        """Login and store token"""
        try:
            response = self.session.post(
                f"{self.base_url}/login", 
                json=self.login_credentials
            )
            
            if response.status_code == 200:
                self.token = response.json().get("data", {}).get("token")
                if self.token:
                    logging.info("✅ Login successful")
                    return True
                else:
                    logging.error("❌ Token missing in response")
                    return False
            else:
                logging.error(f"❌ Login failed: {response.status_code}")
                return False
                
        except Exception as e:
            logging.error(f"❌ Login exception: {e}")
            return False

    def is_logged_in(self) -> bool:
        """Check if user is logged in"""
        return self.token is not None

    def get_session(self) -> requests.Session:
        """Get the authenticated session"""
        return self.session

    def get_token(self) -> Optional[str]:
        """Get the authentication token"""
        return self.token
