#!/usr/bin/env python3
"""
Test script to demonstrate parallel order creation for load testing.
This script shows how to use the new parallel functionality.
"""

import sys
import logging
from login import LoginManager
from orders import OrderCreator

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s: %(message)s")

def test_parallel_orders():
    """Test parallel order creation"""
    try:
        # Initialize login manager
        login_manager = LoginManager()
        
        # Login first
        if not login_manager.login():
            logging.error("❌ Failed to login. Cannot proceed with order creation.")
            return False
        
        # Initialize order creator
        order_creator = OrderCreator(login_manager)
        
        # Test with different configurations
        test_configs = [
            {"count": 5, "workers": 3, "description": "Small test with 5 orders, 3 workers"},
            {"count": 10, "workers": 5, "description": "Medium test with 10 orders, 5 workers"},
            {"count": 20, "workers": 10, "description": "Larger test with 20 orders, 10 workers"}
        ]
        
        for config in test_configs:
            logging.info(f"\n🧪 Testing: {config['description']}")
            order_creator.create_parallel_orders(config["count"], config["workers"])
            
        return True
        
    except Exception as e:
        logging.error(f"❌ Error in test: {e}")
        return False

if __name__ == "__main__":
    print("🧪 Parallel Order Creation Test")
    print("=" * 50)
    
    success = test_parallel_orders()
    
    if success:
        print("\n✅ Test completed successfully!")
    else:
        print("\n❌ Test failed!")
        sys.exit(1)
