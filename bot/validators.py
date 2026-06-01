import re
from typing import Tuple, Optional, Dict, Any

def validate_symbol(symbol: str) -> Tuple[bool, str]:
    """Validates the trading pair symbol."""
    if not symbol:
        return False, "Symbol cannot be empty."
    symbol_clean = symbol.strip().upper()
    # Binance pairs are alphanumeric and usually at least 5 chars long (e.g. BTCUSDT)
    if not re.match(r"^[A-Z0-9]{5,20}$", symbol_clean):
        return False, "Symbol must be alphanumeric and between 5 and 20 characters (e.g. BTCUSDT)."
    return True, symbol_clean

def validate_side(side: str) -> Tuple[bool, str]:
    """Validates the trade side."""
    if not side:
        return False, "Side cannot be empty."
    side_clean = side.strip().upper()
    if side_clean not in ["BUY", "SELL"]:
        return False, "Side must be 'BUY' or 'SELL'."
    return True, side_clean

def validate_order_type(order_type: str) -> Tuple[bool, str]:
    """Validates the order type."""
    if not order_type:
        return False, "Order type cannot be empty."
    type_clean = order_type.strip().upper()
    # Supporting LIMIT, MARKET, and the bonus STOP_MARKET
    valid_types = ["LIMIT", "MARKET", "STOP_MARKET"]
    if type_clean not in valid_types:
        return False, f"Order type must be one of: {', '.join(valid_types)}."
    return True, type_clean

def validate_positive_float(value: Any, name: str) -> Tuple[bool, float]:
    """Validates that value can be cast to a float > 0."""
    try:
        val_float = float(value)
        if val_float <= 0:
            return False, f"{name} must be greater than zero."
        return True, val_float
    except (ValueError, TypeError):
        return False, f"{name} must be a valid number."

def validate_order_params(
    symbol: str,
    side: str,
    order_type: str,
    quantity: Any,
    price: Optional[Any] = None,
    stop_price: Optional[Any] = None
) -> Tuple[bool, Optional[Dict[str, Any]], str]:
    """
    Validates all order parameters and returns a clean dictionary if valid.
    """
    # Validate symbol
    ok, sym = validate_symbol(symbol)
    if not ok:
        return False, None, sym
        
    # Validate side
    ok, sd = validate_side(side)
    if not ok:
        return False, None, sd
        
    # Validate order type
    ok, o_type = validate_order_type(order_type)
    if not ok:
        return False, None, o_type
        
    # Validate quantity
    ok, qty = validate_positive_float(quantity, "Quantity")
    if not ok:
        return False, None, str(qty)
        
    cleaned_params = {
        "symbol": sym,
        "side": sd,
        "type": o_type,
        "quantity": qty
    }
    
    # Validation based on order type
    if o_type == "LIMIT":
        if price is None or str(price).strip() == "":
            return False, None, "Price is required for LIMIT orders."
        ok, prc = validate_positive_float(price, "Price")
        if not ok:
            return False, None, str(prc)
        cleaned_params["price"] = prc
        
    elif o_type == "STOP_MARKET":
        if stop_price is None or str(stop_price).strip() == "":
            return False, None, "Stop Price is required for STOP_MARKET orders."
        ok, stp = validate_positive_float(stop_price, "Stop Price")
        if not ok:
            return False, None, str(stp)
        cleaned_params["stopPrice"] = stp

    return True, cleaned_params, "Validation succeeded."
