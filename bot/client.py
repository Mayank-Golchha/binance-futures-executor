"""
Binance REST client wrapper.
Handles request signing, error handling, rate limit tracking, and exponential backoff retry.
"""
import os
import time
import hmac
import hashlib
import urllib.parse
from typing import Dict, Any, Optional
import requests
from requests.exceptions import RequestException
from .logging_config import logger

class BinanceAPIError(Exception):
    """Exception raised for Binance API errors."""
    def __init__(self, message: str, status_code: int, error_code: Optional[int] = None):
        super().__init__(message)
        self.status_code = status_code
        self.error_code = error_code

class BinanceNetworkError(Exception):
    """Exception raised for transient network failures."""
    pass

class BinanceClient:
    """Wrapper for Binance Futures (USDT-M) Testnet REST API."""
    
    BASE_URL = "https://testnet.binancefuture.com"
    API_KEY = os.getenv("BINANCE_API_KEY", "")
    API_SECRET = os.getenv("BINANCE_API_SECRET", "")
    
    def __init__(self, retries: int = 3, backoff_factor: float = 0.5):
        self.retries = retries
        self.backoff_factor = backoff_factor
        self.session = requests.Session()
        
        if not self.API_KEY or not self.API_SECRET:
            logger.warning("BINANCE_API_KEY or BINANCE_API_SECRET not set in environment. Private endpoints will fail.")
            
    def _generate_signature(self, query_string: str) -> str:
        """Generates HMAC-SHA256 signature for private endpoints."""
        return hmac.new(
            self.API_SECRET.encode('utf-8'),
            query_string.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()
        
    def _sanitize_payload_for_logging(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Removes sensitive data from params before logging."""
        sanitized = params.copy()
        if 'signature' in sanitized:
            sanitized['signature'] = '***'
        return sanitized
        
    def request(self, method: str, endpoint: str, signed: bool = False, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Executes a REST API request with exponential backoff and comprehensive error handling.
        """
        url = f"{self.BASE_URL}{endpoint}"
        params = params or {}
        
        if signed:
            params['timestamp'] = int(time.time() * 1000)
            query_string = urllib.parse.urlencode(params, doseq=True)
            params['signature'] = self._generate_signature(query_string)
            headers = {'X-MBX-APIKEY': self.API_KEY}
        else:
            headers = {}
            
        sanitized_params = self._sanitize_payload_for_logging(params)
        logger.debug(f"Request: {method} {url} | Params: {sanitized_params}")
        
        attempt = 0
        while attempt <= self.retries:
            try:
                response = self.session.request(method, url, params=params, headers=headers, timeout=10)
                
                # Monitor Rate Limits
                weight_used = response.headers.get('X-MBX-USED-WEIGHT-1M')
                if weight_used:
                    logger.debug(f"API Weight Used (1M): {weight_used}")
                    
                response.raise_for_status()
                response_data = response.json()
                logger.debug(f"Response Object: {response_data}")
                return response_data
                
            except requests.exceptions.HTTPError as e:
                status_code = response.status_code
                try:
                    error_data = response.json()
                    error_msg = error_data.get('msg', 'Unknown Error')
                    error_code = error_data.get('code')
                except ValueError:
                    error_msg = response.text
                    error_code = None
                    
                logger.debug(f"HTTPError: {status_code} - {error_msg} (Code: {error_code})")
                
                # Handle Rate Limiting (HTTP 429) gracefully
                if status_code == 429:
                    retry_after = int(response.headers.get('Retry-After', 1))
                    logger.warning(f"Rate limited (HTTP 429). Retrying after {retry_after} seconds.")
                    time.sleep(retry_after)
                    attempt += 1
                    continue
                    
                # Other 4xx client errors should not be retried (e.g., bad signature, insufficient margin)
                if 400 <= status_code < 500:
                    raise BinanceAPIError(f"API Error [{error_code}]: {error_msg}", status_code, error_code) from e
                    
                # 5xx server errors might be transient
                logger.warning(f"Server Error (HTTP {status_code}). Retrying...")
                
            except requests.exceptions.ConnectionError as e:
                logger.warning(f"Network connection error: {e}. Retrying...")
            except requests.exceptions.Timeout as e:
                logger.warning(f"Request timed out. Retrying...")
            except RequestException as e:
                logger.warning(f"Unexpected request error: {e}. Retrying...")
                
            if attempt < self.retries:
                sleep_time = self.backoff_factor * (2 ** attempt)
                logger.debug(f"Retrying in {sleep_time} seconds (Attempt {attempt+1}/{self.retries})...")
                time.sleep(sleep_time)
            
            attempt += 1
            
        raise BinanceNetworkError(f"Max retries ({self.retries}) exceeded for {method} {url}")
