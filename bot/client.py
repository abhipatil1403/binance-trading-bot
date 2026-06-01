import time
import hmac
import hashlib
import requests
from typing import Dict, Any, Optional
from urllib.parse import urlencode
from bot.logging_config import logger

class BinanceFuturesClient:
    """
    Binance USDT-M Futures Testnet Client.
    Handles signed requests and order placement.
    """
    BASE_URL = "https://testnet.binancefuture.com"

    def __init__(self, api_key: str, api_secret: str):
        if not api_key or not api_secret:
            raise ValueError("API Key and Secret must be provided.")
        self.api_key = api_key
        self.api_secret = api_secret
        self.session = requests.Session()
        self.session.headers.update({
            "X-MBX-APIKEY": self.api_key,
            "Content-Type": "application/x-www-form-urlencoded"
        })
        # Calculate time offset if necessary
        self.time_offset = 0
        try:
            self.time_offset = self._sync_time()
            logger.info(f"Synchronized with Binance Futures server. Local time offset: {self.time_offset}ms")
        except Exception as e:
            logger.warning(f"Failed to synchronize time with Binance server: {e}. Using system time.")

    def _sync_time(self) -> int:
        """Fetch server time and compute offset from local time."""
        url = f"{self.BASE_URL}/fapi/v1/time"
        logger.debug(f"Syncing time: GET {url}")
        res = self.session.get(url, timeout=10)
        res.raise_for_status()
        server_time = res.json()["serverTime"]
        local_time = int(time.time() * 1000)
        return server_time - local_time

    def _get_timestamp(self) -> int:
        """Returns the synchronized timestamp in milliseconds."""
        return int(time.time() * 1000) + self.time_offset

    def _sign(self, query_string: str) -> str:
        """Generates HMAC SHA256 signature for signed endpoints."""
        return hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256
        ).hexdigest()

    def send_signed_request(self, method: str, endpoint: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Sends a signed HTTP request to the Binance Futures API.
        """
        if params is None:
            params = {}

        # Add mandatory timestamp
        params["timestamp"] = self._get_timestamp()

        # Build query string and generate signature
        query_string = urlencode(params)
        signature = self._sign(query_string)
        
        # Append signature to query string
        full_query = f"{query_string}&signature={signature}"
        url = f"{self.BASE_URL}{endpoint}"
        
        logger.info(f"API Request: {method} {endpoint} - Params: {params}")
        
        try:
            if method.upper() == "POST":
                response = self.session.post(url, data=full_query, timeout=10)
            elif method.upper() == "GET":
                response = self.session.get(f"{url}?{full_query}", timeout=10)
            elif method.upper() == "DELETE":
                response = self.session.delete(f"{url}?{full_query}", timeout=10)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")

            # Log raw response info
            logger.info(f"API Response Status: {response.status_code}")
            logger.debug(f"API Raw Response: {response.text}")
            
            # Parse json
            res_json = response.json()
            
            if response.status_code != 200:
                error_msg = res_json.get("msg", "Unknown error")
                error_code = res_json.get("code", "Unknown code")
                logger.error(f"Binance API Error: Code {error_code} - {error_msg}")
                raise BinanceAPIException(error_msg, error_code, response.status_code)

            return res_json

        except requests.exceptions.RequestException as e:
            logger.error(f"Network error during API request: {e}")
            raise BinanceNetworkException(f"Network/Connection failure: {e}")

class BinanceAPIException(Exception):
    """Exception raised for errors returned by the Binance API."""
    def __init__(self, message: str, code: Any, http_status: int):
        super().__init__(f"Binance API Error Code {code}: {message} (HTTP {http_status})")
        self.message = message
        self.code = code
        self.http_status = http_status

class BinanceNetworkException(Exception):
    """Exception raised for network or connection failures."""
    pass
