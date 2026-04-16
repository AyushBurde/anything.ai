"""
Order placement logic.

Bridges validated user input to the Binance client API.
Constructs order payloads, submits them, and formats the response.
"""

import logging
from typing import Any, Dict, Optional

from bot.client import BinanceClient

logger = logging.getLogger("trading_bot.orders")


def build_order_params(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float] = None,
    stop_price: Optional[float] = None,
) -> Dict[str, Any]:
    """
    Build the API parameter dictionary for an order.

    Args:
        symbol: Trading pair (e.g., BTCUSDT).
        side: BUY or SELL.
        order_type: MARKET, LIMIT, or STOP.
        quantity: Order quantity.
        price: Limit price (required for LIMIT/STOP).
        stop_price: Trigger price (required for STOP).

    Returns:
        Dictionary ready to be passed to client.place_order().
    """
    params: Dict[str, Any] = {
        "symbol": symbol,
        "side": side,
        "quantity": quantity,
    }

    if order_type == "MARKET":
        params["type"] = "MARKET"

    elif order_type == "LIMIT":
        params["type"] = "LIMIT"
        params["price"] = price
        params["timeInForce"] = "GTC"  # Good Till Cancelled

    elif order_type == "STOP":
        # Stop-Limit order (bonus feature)
        params["type"] = "STOP"
        params["price"] = price
        params["stopPrice"] = stop_price
        params["timeInForce"] = "GTC"

    logger.debug("Built order params: %s", params)
    return params


def place_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float] = None,
    stop_price: Optional[float] = None,
) -> Dict[str, Any]:
    """
    Place an order on Binance Futures Testnet.

    Args:
        client: Authenticated BinanceClient instance.
        symbol: Trading pair.
        side: BUY or SELL.
        order_type: MARKET, LIMIT, or STOP.
        quantity: Order quantity.
        price: Limit price (for LIMIT/STOP orders).
        stop_price: Stop trigger price (for STOP orders).

    Returns:
        Order response from Binance API.
    """
    params = build_order_params(
        symbol=symbol,
        side=side,
        order_type=order_type,
        quantity=quantity,
        price=price,
        stop_price=stop_price,
    )

    logger.info(
        "Placing %s %s order: %s qty=%s price=%s stop=%s",
        order_type,
        side,
        symbol,
        quantity,
        price,
        stop_price,
    )

    response = client.place_order(**params)

    logger.info(
        "Order placed successfully: orderId=%s status=%s",
        response.get("orderId"),
        response.get("status"),
    )

    return response


def format_order_response(response: Dict[str, Any]) -> str:
    """
    Format the API order response into a human-readable string.

    Args:
        response: Raw order response dictionary from Binance.

    Returns:
        Formatted multi-line string for display.
    """
    lines = [
        "",
        "+----------------------------------------------+",
        "|           ORDER RESPONSE DETAILS             |",
        "+----------------------------------------------+",
        "",
        f"  Order ID      : {response.get('orderId', 'N/A')}",
        f"  Symbol        : {response.get('symbol', 'N/A')}",
        f"  Side          : {response.get('side', 'N/A')}",
        f"  Type          : {response.get('type', 'N/A')}",
        f"  Status        : {response.get('status', 'N/A')}",
        f"  Quantity      : {response.get('origQty', 'N/A')}",
        f"  Executed Qty  : {response.get('executedQty', 'N/A')}",
        f"  Price         : {response.get('price', 'N/A')}",
        f"  Avg Price     : {response.get('avgPrice', 'N/A')}",
        f"  Stop Price    : {response.get('stopPrice', 'N/A')}",
        f"  Time In Force : {response.get('timeInForce', 'N/A')}",
        f"  Order Time    : {response.get('updateTime', 'N/A')}",
        "",
    ]

    status = response.get("status", "")
    if status in ("FILLED", "NEW", "PARTIALLY_FILLED"):
        lines.append("  [OK] Order submitted successfully!")
    else:
        lines.append(f"  [WARN] Order status: {status}")

    lines.append("")
    return "\n".join(lines)


def format_order_request_summary(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float] = None,
    stop_price: Optional[float] = None,
) -> str:
    """
    Format a summary of the order request before submission.

    Returns:
        Multi-line string summarizing what will be submitted.
    """
    lines = [
        "",
        "+----------------------------------------------+",
        "|           ORDER REQUEST SUMMARY              |",
        "+----------------------------------------------+",
        "",
        f"  Symbol        : {symbol}",
        f"  Side          : {side}",
        f"  Order Type    : {order_type}",
        f"  Quantity      : {quantity}",
    ]

    if price is not None:
        lines.append(f"  Price         : {price}")
    if stop_price is not None:
        lines.append(f"  Stop Price    : {stop_price}")

    lines.extend(["", "  Submitting to Binance Futures Testnet...", ""])
    return "\n".join(lines)
