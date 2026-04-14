"""
M-PESA Integration Service
Daraja API integration for STK Push and payment callbacks
"""
import base64
import requests
from requests.auth import HTTPBasicAuth
import time
from datetime import datetime
from django.conf import settings
import logging

logger = logging.getLogger(__name__)


class MpesaService:
    """
    M-PESA Daraja API Service
    """
    
    def __init__(self):
        # Explicitly strip credentials to prevent hidden whitespace issues
        self.environment = str(getattr(settings, 'MPESA_ENVIRONMENT', 'sandbox')).strip().lower()
        self.consumer_key = str(getattr(settings, 'MPESA_CONSUMER_KEY', '')).strip()
        self.consumer_secret = str(getattr(settings, 'MPESA_CONSUMER_SECRET', '')).strip()
        self.shortcode = str(getattr(settings, 'MPESA_SHORTCODE', '174379')).strip()
        self.passkey = str(getattr(settings, 'MPESA_PASSKEY', '')).strip()
        self.callback_url = str(getattr(settings, 'MPESA_CALLBACK_URL', '')).strip()
        
        if self.environment == 'sandbox':
            self.base_url = 'https://sandbox.safaricom.co.ke'
        else:
            self.base_url = 'https://api.safaricom.co.ke'
        
        self.simulate = getattr(settings, 'MPESA_SIMULATE', False)
        logger.info(f"MpesaService Initialized. Env: {self.environment}, Sim: {self.simulate}")
    
    def get_access_token(self):
        """
        Generate OAuth access token
        """
        try:
            url = f"{self.base_url}/oauth/v1/generate?grant_type=client_credentials"
            
            # Using HTTPBasicAuth is more robust than manual base64 encoding
            response = requests.get(
                url, 
                auth=HTTPBasicAuth(self.consumer_key, self.consumer_secret)
            )
            
            if response.status_code != 200:
                logger.error(f"M-PESA Auth Failed: Status {response.status_code} - {response.text}")
                return None
            
            token = response.json().get('access_token')
            if token:
                logger.info(f"M-PESA Access Token generated successfully (Length: {len(token)})")
            else:
                logger.error("M-PESA Auth response missing access_token key")
                
            return token
        
        except Exception as e:
            logger.error(f"M-PESA OAuth Exception: {str(e)}")
            return None
    
    def generate_password(self):
        """
        Generate password for STK push
        """
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
        password_string = f"{self.shortcode}{self.passkey}{timestamp}"
        encoded_password = base64.b64encode(password_string.encode()).decode()
        return encoded_password, timestamp
    
    def stk_push(self, phone_number, amount, account_reference, transaction_desc):
        """
        Initiate STK Push request
        """
        # --- SIMULATION MODE ---
        if self.simulate:
            logger.info(f"[SIMULATION] Initiating Mock STK Push for {phone_number} - Amount: {amount}")
            time.sleep(2) # Simulate network delay
            return {
                'success': True,
                'message': 'Success. Request accepted for processing (SIMULATED)',
                'checkout_request_id': f'ws_CO_simulated_{int(time.time())}',
                'merchant_request_id': 'sim_merchant_123',
                'response_code': '0'
            }
        # -----------------------

        try:
            access_token = self.get_access_token()
            if not access_token:
                return {'success': False, 'message': 'Failed to get access token'}
            
            password, timestamp = self.generate_password()
            
            url = f"{self.base_url}/mpesa/stkpush/v1/processrequest"
            
            headers = {
                'Authorization': f'Bearer {access_token}',
                'Content-Type': 'application/json'
            }
            
            # Ensure amount is an integer
            try:
                clean_amount = int(float(amount))
            except:
                clean_amount = 1
                
            payload = {
                'BusinessShortCode': self.shortcode,
                'Password': password,
                'Timestamp': timestamp,
                'TransactionType': 'CustomerPayBillOnline',
                'Amount': clean_amount,
                'PartyA': phone_number,
                'PartyB': self.shortcode,
                'PhoneNumber': phone_number,
                'CallBackURL': self.callback_url,
                'AccountReference': account_reference,
                'TransactionDesc': transaction_desc
            }
            
            logger.info(f"Initiating STK Push to {url} with Payload: {payload}")
            
            response = requests.post(url, json=payload, headers=headers)
            
            # Handle non-JSON responses (rare but possible in case of gateway timeout)
            try:
                response_data = response.json()
            except:
                logger.error(f"M-PESA Response not JSON: {response.text}")
                return {
                    'success': False,
                    'message': f"Gateway Error: {response.status_code}",
                    'response_code': str(response.status_code)
                }
            
            logger.info(f"M-PESA Raw Response: {response_data}")
            
            # Success logic
            response_code = response_data.get('ResponseCode')
            success = response_code == '0'
            
            # Extract descriptive message
            # 1. Look for ResponseDescription (Success path)
            # 2. Look for errorMessage (Common error path)
            # 3. Look for CustomerMessage (Sometimes present)
            # 4. Fallback to generic text
            message = response_data.get('ResponseDescription') or \
                      response_data.get('errorMessage') or \
                      response_data.get('CustomerMessage') or \
                      f"Error Code: {response_data.get('errorCode', 'Unknown')}"
            
            return {
                'success': success,
                'message': message,
                'checkout_request_id': response_data.get('CheckoutRequestID'),
                'merchant_request_id': response_data.get('MerchantRequestID'),
                'response_code': response_code or response_data.get('errorCode')
            }
        
        except Exception as e:
            logger.error(f"STK Push Exception: {str(e)}")
            return {
                'success': False,
                'message': f'Payment initiation system error: {str(e)}'
            }
    
    def query_transaction(self, checkout_request_id):
        """
        Query STK Push transaction status
        """
        try:
            access_token = self.get_access_token()
            if not access_token:
                return {'success': False, 'message': 'Failed to get access token'}
            
            password, timestamp = self.generate_password()
            
            url = f"{self.base_url}/mpesa/stkpushquery/v1/query"
            
            headers = {
                'Authorization': f'Bearer {access_token}',
                'Content-Type': 'application/json'
            }
            
            payload = {
                'BusinessShortCode': self.shortcode,
                'Password': password,
                'Timestamp': timestamp,
                'CheckoutRequestID': checkout_request_id
            }
            
            response = requests.post(url, json=payload, headers=headers)
            return response.json()
        
        except Exception as e:
            logger.error(f"Transaction query failed: {str(e)}")
            return {'success': False, 'message': str(e)}
