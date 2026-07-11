"""
Strict payload and input parameter validation.
"""
from typing import Optional, Literal
from .logging_config import logger

class ValidationError(Exception):
    """Custom exception for validation failures."""
    pass

def validate_symbol(symbol: str) -> str:
    """Validates the trading symbol."""
    if not symbol or not isinstance(symbol, str):
        raise ValidationError("Symbol must be a non-empty string.")
    if not symbol.isupper():
        raise ValidationError(f"Symbol must be uppercase. Received: {symbol}")
    if not symbol.isalnum():
        raise ValidationError(f"Symbol must contain only alphanumeric characters. Received: {symbol}")
    return symbol

def validate_side(side: str) -> Literal['BUY', 'SELL']:
    """Validates the order side."""
    side_upper = side.upper()
    if side_upper not in ('BUY', 'SELL'):
        raise ValidationError(f"Invalid side: {side}. Must be 'BUY' or 'SELL'.")
    return side_upper # type: ignore

def validate_order_type(order_type: str) -> Literal['MARKET', 'LIMIT']:
    """Validates the order type."""
    ot_upper = order_type.upper()
    if ot_upper not in ('MARKET', 'LIMIT'):
        raise ValidationError(f"Invalid order type: {order_type}. Must be 'MARKET' or 'LIMIT'.")
    return ot_upper # type: ignore

def validate_quantity(quantity: float) -> float:
    """Validates the order quantity."""
    if not isinstance(quantity, (int, float)):
        raise ValidationError(f"Quantity must be a number. Received: {quantity}")
    if quantity <= 0:
        raise ValidationError(f"Quantity must be positive. Received: {quantity}")
    return float(quantity)

def validate_price(price: Optional[float], order_type: str) -> Optional[float]:
    """Validates the order price based on the order type."""
    if order_type == 'LIMIT':
        if price is None:
            raise ValidationError("Price is required for LIMIT orders.")
        if not isinstance(price, (int, float)):
            raise ValidationError(f"Price must be a number. Received: {price}")
        if price <= 0:
            raise ValidationError(f"Price must be positive. Received: {price}")
        return float(price)
    elif order_type == 'MARKET':
        if price is not None:
            logger.warning("Price provided for a MARKET order. It will be ignored.")
        return None
    return price
