#!/usr/bin/env python3
"""
Main entry point for the SDI Load Testing application.
Usage: python main.py orders [count]
"""

import sys
import logging
from typing import Optional

from login import LoginManager
from orders import OrderCreator

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s: %(message)s")

def print_usage():
    """Print usage instructions"""
    print("SDI Load Testing Tool")
    print("Usage:")
    print("  python main.py orders [count] [--parallel] [--workers N]")
    print("")
    print("Commands:")
    print("  orders [count]  - Create orders (default: 1 order)")
    print("")
    print("Options:")
    print("  --parallel      - Create orders in parallel (for load testing)")
    print("  --workers N     - Number of parallel workers (default: 10)")
    print("")
    print("Examples:")
    print("  python main.py orders")
    print("  python main.py orders 10")
    print("  python main.py orders 100 --parallel")
    print("  python main.py orders 100 --parallel --workers 20")

def create_orders(count: int = 1, parallel: bool = False, workers: int = 10):
    """Create orders with the specified count"""
    try:
        # Initialize login manager
        login_manager = LoginManager()
        
        # Login first
        if not login_manager.login():
            logging.error("❌ Failed to login. Cannot proceed with order creation.")
            return False
        
        # Initialize order creator with login manager
        order_creator = OrderCreator(login_manager)
        
        # Create orders
        if count == 1:
            logging.info("🚀 Creating single order...")
            success = order_creator.create_single_order()
            if success:
                logging.info("✅ Single order creation completed successfully!")
                return True
            else:
                logging.error("❌ Single order creation failed!")
                return False
        else:
            if parallel:
                logging.info(f"🚀 Creating {count} orders in parallel with {workers} workers...")
                order_creator.create_parallel_orders(count, workers)
            else:
                logging.info(f"🚀 Creating {count} orders sequentially...")
                order_creator.create_bulk_orders(count)
            return True
            
    except Exception as e:
        logging.error(f"❌ Error creating orders: {e}")
        return False

def main():
    """Main entry point"""
    if len(sys.argv) < 2:
        print_usage()
        return
    
    command = sys.argv[1].lower()
    
    if command == "orders":
        # Parse arguments
        count = 1
        parallel = False
        workers = 10
        
        # Parse command line arguments
        i = 2
        while i < len(sys.argv):
            arg = sys.argv[i]
            
            if arg == "--parallel":
                parallel = True
            elif arg == "--workers":
                if i + 1 < len(sys.argv):
                    try:
                        workers = int(sys.argv[i + 1])
                        if workers < 1:
                            logging.error("❌ Workers must be a positive integer")
                            return
                        i += 1  # Skip the workers value
                    except ValueError:
                        logging.error("❌ Workers must be a valid integer")
                        return
                else:
                    logging.error("❌ --workers requires a value")
                    return
            elif arg.isdigit():
                # This is the count parameter
                try:
                    count = int(arg)
                    if count < 1:
                        logging.error("❌ Count must be a positive integer")
                        return
                except ValueError:
                    logging.error("❌ Count must be a valid integer")
                    return
            else:
                logging.error(f"❌ Unknown argument: {arg}")
                print_usage()
                return
            
            i += 1
        
        # Create orders
        success = create_orders(count, parallel, workers)
        if not success:
            sys.exit(1)
    
    elif command == "help" or command == "-h" or command == "--help":
        print_usage()
    
    else:
        logging.error(f"❌ Unknown command: {command}")
        print_usage()
        sys.exit(1)

if __name__ == "__main__":
    main()
