from typing import Dict, Any, Optional
from bot.client import BinanceFuturesClient
from bot.logging_config import logger

def place_futures_order(
    client: BinanceFuturesClient,
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float] = None,
    stop_price: Optional[float] = None
) -> Dict[str, Any]:
    """
    Constructs the order payload and dispatches it to the Binance client.
    """
    params: Dict[str, Any] = {
        "symbol": symbol,
        "side": side,
        "type": order_type,
        "quantity": quantity
    }

    if order_type == "LIMIT":
        params["price"] = price
        # GTC = Good Till Cancelled is standard for limit orders
        params["timeInForce"] = "GTC"
        
    elif order_type == "STOP_MARKET":
        params["stopPrice"] = stop_price

    logger.info(f"Preparing order placement payload: {params}")
    
    # Send order placement request
    try:
        response = client.send_signed_request("POST", "/fapi/v1/order", params)
        logger.info(f"Order successfully executed/placed. ID: {response.get('orderId')}")
        return response
    except Exception as e:
        logger.error(f"Failed to place order in orders.py layer: {e}")
        raise e
