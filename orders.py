import requests
import random
import logging
from typing import Optional, Dict, Any
import json
from login import LoginManager
from concurrent.futures import ThreadPoolExecutor, as_completed
import time

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s: %(message)s")

class OrderCreator:
    def __init__(self, login_manager: LoginManager):
        self.base_url = "https://testapi.advanzinnovation.com"
        self.login_manager = login_manager
        self.session = login_manager.get_session()
        
        # Configuration - adjust these as needed
        self.config = {
            "facility_id": 2,
            "location_id": 1, 
            "patient_id": 10,
            "test_id": 10,
            "physician_id": 112
        }

    def get_headers(self) -> Dict[str, str]:
        """Get authorization headers"""
        return self.login_manager.get_headers()

    def generate_barcode(self) -> str:
        """Generate random barcode like RFPA-123456"""
        return f"RFPA-{random.randint(100000, 999999)}"

    def create_order(self) -> Optional[int]:
        """Step 1: Create order and return order_id"""
        try:
            order_data = {
                "facilityId": self.config["facility_id"],
                "locationId": self.config["location_id"],
                "patientId": self.config["patient_id"]
            }

            response = self.session.post(
                f"{self.base_url}/order/add",
                json=order_data,
                headers=self.get_headers()
            )

            if response.status_code == 200:
                order_id = response.json().get("data", {}).get("id")
                if order_id:
                    logging.info(f"✅ Order created: {order_id}")
                    return order_id
                else:
                    logging.error("❌ Order ID missing in response")
                    return None
            else:
                logging.error(f"❌ Create order failed: {json.dumps(response.json())}")
                return None

        except Exception as e:
            logging.error(f"❌ Create order exception: {e}")
            return None

    def add_sample(self, order_id: int) -> Optional[int]:
        """Step 2: Add sample to order and return sample_id"""
        try:
            barcode = self.generate_barcode()
            sample_data = {
                "orderType": "test",
                "testId": self.config["test_id"],
                "externalReferenceNumber": "",
                "testOrderCode": "RFPA",
                "reasonForVisit": "",
                "medicationDetails": [],
                "sample": [
                    {
                        "testId": self.config["test_id"],
                        "barcode": barcode,
                        "testName": "Respiratory Focus Panel",
                        "sampleType": "urine",
                        "testCode": "RFPA",
                        "medicationDetails": [],
                        "sampleBarcodeId": "188080",
                        "isBarcodeGenerated": True,
                        "isPanel": False,
                        "panelId": "",
                        "reasonForVisit": "",
                        "physicianId": 109,
                        "externalReferenceNumber": "",
                        "orderType": "test",
                        "dateOfCollection": None,
                        "proposedDateOfCollection": None,
                        "isReflexTest": False
                    }
                ],
                "isBasicDetailsFilled": True,
                "isPanelExpand": True,
                "sampleId": "",
                "isSubmitted": False,
                "sampleName": "Respiratory Focus Panel",
                "physicianId": 109,
                "patientId": 998
            }

            response = self.session.post(
                f"{self.base_url}/order/{order_id}/addSample",
                json=sample_data,
                headers=self.get_headers()
            )

            if response.status_code == 200:
                logging.info(f"✅ Sample added: {barcode}")
                # Extract sample ID from response
                sample_info = response.json().get("data", [{}])[0]
                return sample_info.get("testOrderSampleId", 1959)  # Fallback ID
            else:
                logging.error(f"❌ Add sample failed: {response.status_code}")
                return None

        except Exception as e:
            logging.error(f"❌ Add sample exception: {e}")
            return None

    def edit_sample(self, sample_id: int, order_id: int) -> bool:
        """Step 3: Edit sample details"""
        try:
            edit_data = {
                "isBasicDetailsFilled": True,
                "isSubmitted": True,
                "isPanelExpand": True,
                "testId": self.config["test_id"],
                "orderSampleGroupingId": 2274,
                "orderType": "test",
                "externalReferenceNumber": "",
                "reasonForVisit": "",
                "sampleName": "Respiratory Focus Panel",
                "medicationDetails": [],
                "sample": [
                    {
                        "testId": self.config["test_id"],
                        "testName": "Respiratory Focus Panel",
                        "barcode": self.generate_barcode(),
                        "sampleBarcodeId": "248315",
                        "dateOfCollection": "2025-08-05",
                        "timeOfCollection": "08:19",
                        "proposedDateOfCollection": None,
                        "proposedTimeOfCollection": None,
                        "isBasicDetailsFilled": True,
                        "sampleId": 1959,
                        "isPriorityOrder": False,
                        "priorityOrderStatus": "Routine",
                        "resultSentToPatient": False,
                        "medicationDetails": [],
                        "cptCodeDetails": [],
                        "testDetails": {"testCategory": "General"},
                        "testOrderSampleId": sample_id,
                        "billingMode": "cash",
                        "icdCodes": [],
                        "isPanel": False,
                        "panelId": None,
                        "reasonForVisit": "",
                        "physicianId": self.config["physician_id"],
                        "externalReferenceNumber": "",
                        "orderType": "test",
                        "orderId": order_id,
                        "icdCodeDetails": [],
                        "cptCodes": []
                    }
                ],
                "physicianId": self.config["physician_id"],
                "patientId": 998
            }

            response = self.session.put(
                f"{self.base_url}/orderSample/editOrderSample",
                json=edit_data,
                headers=self.get_headers()
            )

            if response.status_code == 200:
                logging.info(f"✅ Sample edited successfully")
                return True
            else:
                logging.error(f"❌ Edit sample failed: {response.status_code}")
                return False

        except Exception as e:
            logging.error(f"❌ Edit sample exception: {e}")
            return False

    def mark_payment_completed(self, sample_id: int, order_id: int) -> bool:
        """Step 4: Mark payment as completed"""
        try:
            payload = {"samples": [sample_id]}

            response = self.session.put(
                f"{self.base_url}/orderSample/{order_id}/markPaymentCompleted",
                json=payload,
                headers=self.get_headers()
            )

            if response.status_code == 200:
                logging.info("✅ Payment marked as completed")
                return True
            else:
                logging.error(f"❌ Mark payment failed: {response.status_code}")
                return False

        except Exception as e:
            logging.error(f"❌ Mark payment exception: {e}")
            return False

    def place_order(self, sample_id: int, order_id: int) -> bool:
        """Step 5: Place the final order"""
        try:
            payload = {"samples": [sample_id]}

            response = self.session.put(
                f"{self.base_url}/order/{order_id}/placeOrder",
                json=payload,
                headers=self.get_headers()
            )

            if response.status_code == 200:
                logging.info("✅ Order placed successfully")
                return True
            else:
                logging.error(f"❌ Place order failed: {response.status_code}")
                return False

        except Exception as e:
            logging.error(f"❌ Place order exception: {e}")
            return False

    def create_single_order(self) -> bool:
        """Create one complete order with all steps"""
        # Step 1: Create order
        order_id = self.create_order()
        if not order_id:
            return False

        # Step 2: Add sample
        sample_id = self.add_sample(order_id)
        if not sample_id:
            return False

        # Step 3: Edit sample
        if not self.edit_sample(sample_id, order_id):
            return False

        # Step 4: Mark payment completed
        if not self.mark_payment_completed(sample_id, order_id):
            return False

        # Step 5: Place order
        if not self.place_order(sample_id, order_id):
            return False

        return True

    def create_bulk_orders(self, count: int = 100):
        """Create multiple orders in sequence"""
        if not self.login_manager.is_logged_in():
            logging.error("❌ Cannot proceed without login")
            return

        successful_orders = 0
        
        logging.info(f"🚀 Starting bulk creation of {count} orders...")
        
        for i in range(1, count + 1):
            logging.info(f"\n📦 Creating order {i}/{count}...")
            
            if self.create_single_order():
                successful_orders += 1
                logging.info(f"✅ Order {i} completed successfully")
            else:
                logging.error(f"❌ Order {i} failed")
            
            # Optional: Small delay to avoid overwhelming the API
            # import time
            # time.sleep(0.5)

        logging.info(f"\n🎉 Bulk creation completed!")
        logging.info(f"✅ Successful: {successful_orders}/{count}")
        logging.info(f"❌ Failed: {count - successful_orders}/{count}")

    def create_parallel_orders(self, count: int = 100, max_workers: int = 10):
        """Create multiple orders in parallel for load testing"""
        if not self.login_manager.is_logged_in():
            logging.error("❌ Cannot proceed without login")
            return

        successful_orders = 0
        failed_orders = 0
        
        logging.info(f"🚀 Starting parallel creation of {count} orders with {max_workers} workers...")
        start_time = time.time()
        
        # Create a list of order numbers for tracking
        order_numbers = list(range(1, count + 1))
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # Submit all order creation tasks
            future_to_order = {
                executor.submit(self._create_single_order_with_retry, order_num): order_num 
                for order_num in order_numbers
            }
            
            # Process completed orders
            for future in as_completed(future_to_order):
                order_num = future_to_order[future]
                try:
                    success = future.result()
                    if success:
                        successful_orders += 1
                        logging.info(f"✅ Order {order_num} completed successfully")
                    else:
                        failed_orders += 1
                        logging.error(f"❌ Order {order_num} failed")
                except Exception as e:
                    failed_orders += 1
                    logging.error(f"❌ Order {order_num} failed with exception: {e}")
        
        end_time = time.time()
        duration = end_time - start_time
        
        logging.info(f"\n🎉 Parallel creation completed!")
        logging.info(f"⏱️  Total time: {duration:.2f} seconds")
        logging.info(f"📊 Orders per second: {count/duration:.2f}")
        logging.info(f"✅ Successful: {successful_orders}/{count}")
        logging.info(f"❌ Failed: {failed_orders}/{count}")

    def _create_single_order_with_retry(self, order_num: int, max_retries: int = 3) -> bool:
        """Create a single order with retry logic for parallel execution"""
        for attempt in range(max_retries):
            try:
                success = self.create_single_order()
                if success:
                    return True
                else:
                    if attempt < max_retries - 1:
                        logging.warning(f"⚠️  Order {order_num} attempt {attempt + 1} failed, retrying...")
                        time.sleep(0.5)  # Small delay before retry
            except Exception as e:
                if attempt < max_retries - 1:
                    logging.warning(f"⚠️  Order {order_num} attempt {attempt + 1} failed with exception: {e}, retrying...")
                    time.sleep(0.5)
                else:
                    logging.error(f"❌ Order {order_num} failed after {max_retries} attempts: {e}")
        
        return False
    







    