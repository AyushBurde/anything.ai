"""
Input validation for trading bot orders.

Validates user-supplied parameters before they reach the API,
providing clear, actionable error messages.
"""

import logging
from typing import Optional

logger = logging.getLogger("trading_bot.validators")

# Supported values
VALID_SIDES = ("BUY", "SELL")
VALID_ORDER_TYPES = ("MARKET", "LIMIT", "STOP")  # STOP = Stop-Limit (bonus)


class ValidationError(Exception):
    """Raised when user input fails validation."""
    pass


def validate_symbol(symbol: str) -> str:
    """
    Validate and normalize a trading symbol.

    Rules:
      - Must be non-empty
      - Must be alphanumeric (e.g., BTCUSDT)
      - Converted to uppercase

    Returns:
        Normalized symbol string.
    """
    if not symbol or not symbol.strip():
        raise ValidationError("Symbol must not be empty.")

    symbol = symbol.strip().upper()

    if not symbol.isalnum():
        raise ValidationError(
            f"Invalid symbol '{symbol}'. Must be alphanumeric (e.g., BTCUSDT)."
        )

    if len(symbol) < 2:
        raise ValidationError(
            f"Invalid symbol '{symbol}'. Too short — expected something like BTCUSDT."
        )

    logger.debug("Symbol validated: %s", symbol)
    return symbol


def validate_side(side: str) -> str:
    """
    Validate order side.

    Returns:
        'BUY' or 'SELL'.
    """
    if not side:
        raise ValidationError("Side must not be empty.")

    side = side.strip().upper()

    if side not in VALID_SIDES:
        raise ValidationError(
            f"Invalid side '{side}'. Must be one of: {', '.join(VALID_SIDES)}"
        )

    logger.debug("Side validated: %s", side)
    return side


def validate_order_type(order_type: str) -> str:
    """
    Validate order type.

    Returns:
        'MARKET', 'LIMIT', or 'STOP'.
    """
    if not order_type:
        raise ValidationError("Order type must not be empty.")

    order_type = order_type.strip().upper()

    if order_type not in VALID_ORDER_TYPES:
        raise ValidationError(
            f"Invalid order type '{order_type}'. "
            f"Must be one of: {', '.join(VALID_ORDER_TYPES)}"
        )

    logger.debug("Order type validated: %s", order_type)
    return order_type


def validate_quantity(quantity: str) -> float:
    """
    Validate order quantity.

    Returns:
        Quantity as a positive float.
    """
    try:
        qty = float(quantity)
    except (ValueError, TypeError):
        raise ValidationError(
            f"Invalid quantity '{quantity}'. Must be a positive number."
        )

    if qty <= 0:
        raise ValidationError(
            f"Invalid quantity '{qty}'. Must be greater than zero."
        )

    logger.debug("Quantity validated: %s", qty)
    return qty


def validate_price(price: Optional[str], order_type: str) -> Optional[float]:
    """
    Validate order price.

    - Required for LIMIT and STOP orders
    - Ignored for MARKET orders

    Returns:
        Price as a positive float, or None for MARKET orders.
    """
    if order_type == "MARKET":
        if price is not None:
            logger.debug("Price ignored for MARKET order.")
        return None

    if price is None or str(price).strip() == "":
        raise ValidationError(
            f"Price is required for {order_type} orders."
        )

    try:
        p = float(price)
    except (ValueError, TypeError):
        raise ValidationError(
            f"Invalid price '{price}'. Must be a positive number."
        )

    if p <= 0:
        raise ValidationError(
            f"Invalid price '{p}'. Must be greater than zero."
        )

    logger.debug("Price validated: %s", p)
    return p


def validate_stop_price(stop_price: Optional[str], order_type: str) -> Optional[float]:
    """
    Validate stop price (for Stop-Limit orders only).

    Returns:
        Stop price as a positive float, or None if not applicable.
    """
    if order_type != "STOP":
        return None

    if stop_price is None or str(stop_price).strip() == "":
        raise ValidationError("Stop price is required for STOP (Stop-Limit) orders.")

    try:
        sp = float(stop_price)
    except (ValueError, TypeError):
        raise ValidationError(
            f"Invalid stop price '{stop_price}'. Must be a positive number."
        )

    if sp <= 0:
        raise ValidationError(
            f"Invalid stop price '{sp}'. Must be greater than zero."
        )

    logger.debug("Stop price validated: %s", sp)
    return sp


def validate_order_params(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: Optional[str] = None,
    stop_price: Optional[str] = None,
) -> dict:
    """
    Validate all order parameters together.

    Returns:
        Dictionary of validated parameters ready for the API.

    Raises:
        ValidationError: If any parameter is invalid.
    """
    validated = {
        "symbol": validate_symbol(symbol),
        "side": validate_side(side),
        "order_type": validate_order_type(order_type),
        "quantity": validate_quantity(quantity),
        "price": validate_price(price, order_type.strip().upper()),
        "stop_price": validate_stop_price(stop_price, order_type.strip().upper()),
    }

    logger.info(
        "All parameters validated: %s %s %s qty=%s price=%s stop=%s",
        validated["order_type"],
        validated["side"],
        validated["symbol"],
        validated["quantity"],
        validated["price"],
        validated["stop_price"],
    )

    return validated
