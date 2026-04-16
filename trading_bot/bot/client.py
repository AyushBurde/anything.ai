"""
Binance Futures Testnet client.

Handles authentication (HMAC-SHA256 signing), request construction,
and HTTP communication with the Binance Futures Testnet API.
"""

import hashlib
import hmac
import logging
import time
from typing import Any, Dict, Optional
from urllib.parse import urlencode

import requests

logger = logging.getLogger("trading_bot.client")

# Binance Futures Testnet base URL
BASE_URL = "https://testnet.binancefuture.com"

# Timeout for all HTTP requests (seconds)
REQUEST_TIMEOUT = 10


class BinanceClientError(Exception):
    """Raised when the Binance API returns an error response."""

    def __init__(self, status_code: int, code: int, message: str):
        self.status_code = status_code
        self.code = code
        self.message = message
        super().__init__(f"API Error {code}: {message} (HTTP {status_code})")


class BinanceNetworkError(Exception):
    """Raised when a network-level failure occurs."""
    pass


class BinanceClient:
    """
    Low-level client for the Binance Futures Testnet API.

    Responsibilities:
      - Sign requests with HMAC-SHA256
      - Attach API key headers
      - Send HTTP requests with proper error handling
      - Return parsed JSON responses
    """

    def __init__(self, api_key: str, api_secret: str):
        """
        Args:
            api_key: Binance Futures Testnet API key.
            api_secret: Binance Futures Testnet API secret.
        """
        if not api_key or not api_secret:
            raise ValueError("API key and secret must not be empty.")

        self.api_key = api_key
        self.api_secret = api_secret
        self.session = requests.Session()
        self.session.headers.update({
            "X-MBX-APIKEY": self.api_key,
            "Content-Type": "application/x-www-form-urlencoded",
        })
        logger.debug("BinanceClient initialized (key=…%s)", self.api_key[-6:])

    def _generate_signature(self, params: Dict[str, Any]) -> str:
        """Create HMAC-SHA256 signature for the given parameters."""
        query_string = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        return signature

    def _get_timestamp(self) -> int:
        """Return current timestamp in milliseconds."""
        return int(time.time() * 1000)

    def _request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        signed: bool = True,
    ) -> Dict[str, Any]:
        """
        Send an authenticated request to the Binance API.

        Args:
            method: HTTP method (GET, POST, DELETE).
            endpoint: API endpoint path (e.g., /fapi/v1/order).
            params: Query/body parameters.
            signed: Whether to sign the request.

        Returns:
            Parsed JSON response as a dictionary.

        Raises:
            BinanceClientError: On API-level errors (4xx/5xx with error body).
            BinanceNetworkError: On network-level failures.
        """
        url = f"{BASE_URL}{endpoint}"
        params = params or {}

        if signed:
            params["timestamp"] = self._get_timestamp()
            params["signature"] = self._generate_signature(params)

        logger.debug(
            "API Request: %s %s | params=%s",
            method,
            endpoint,
            {k: v for k, v in params.items() if k != "signature"},
        )

        try:
            response = self.session.request(
                method=method,
                url=url,
                params=params if method == "GET" else None,
                data=params if method != "GET" else None,
                timeout=REQUEST_TIMEOUT,
            )
        except requests.exceptions.ConnectionError as exc:
            logger.error("Network error: %s", exc)
            raise BinanceNetworkError(f"Connection failed: {exc}") from exc
        except requests.exceptions.Timeout as exc:
            logger.error("Request timed out: %s", exc)
            raise BinanceNetworkError(f"Request timed out: {exc}") from exc
        except requests.exceptions.RequestException as exc:
            logger.error("Request failed: %s", exc)
            raise BinanceNetworkError(f"Request failed: {exc}") from exc

        logger.debug(
            "API Response: HTTP %d | body=%s",
            response.status_code,
            response.text[:500],
        )

        # Parse response
        try:
            data = response.json()
        except ValueError:
            logger.error("Invalid JSON response: %s", response.text[:200])
            raise BinanceClientError(
                response.status_code, -1, "Invalid JSON in response"
            )

        # Check for API errors
        if response.status_code >= 400:
            error_code = data.get("code", -1)
            error_msg = data.get("msg", "Unknown error")
            logger.error(
                "API error: code=%s msg=%s (HTTP %d)",
                error_code,
                error_msg,
                response.status_code,
            )
            raise BinanceClientError(response.status_code, error_code, error_msg)

        return data

    # ── Public API methods ──────────────────────────────────────────────

    def place_order(self, **params) -> Dict[str, Any]:
        """
        Place a new order on Binance Futures Testnet.

        Args:
            **params: Order parameters (symbol, side, type, quantity, etc.)

        Returns:
            Order response dictionary from Binance.
        """
        return self._request("POST", "/fapi/v1/order", params=params)

    def get_exchange_info(self) -> Dict[str, Any]:
        """Fetch exchange trading rules and symbol info."""
        return self._request("GET", "/fapi/v1/exchangeInfo", signed=False)

    def get_ticker_price(self, symbol: str) -> Dict[str, Any]:
        """Fetch latest price for a symbol."""
        return self._request(
            "GET", "/fapi/v1/ticker/price", params={"symbol": symbol}, signed=False
        )

    def get_account_info(self) -> Dict[str, Any]:
        """Fetch account information (balances, positions)."""
        return self._request("GET", "/fapi/v2/account")
