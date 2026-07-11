"""
Order placement and verification business logic.
"""
from typing import Dict, Any, Optional
from .client import BinanceClient, BinanceAPIError, BinanceNetworkError
from .validators import validate_symbol, validate_side, validate_order_type, validate_quantity, validate_price, ValidationError
from .logging_config import logger

class OrderManager:
    """Manages order creation and execution via the BinanceClient."""
    
    def __init__(self):
        self.client = BinanceClient()
        
    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Validates inputs and places an order on Binance Futures.
        Returns the simplified order result dictionary or None on failure.
        """
        try:
            # 1. Validation
            valid_symbol = validate_symbol(symbol)
            valid_side = validate_side(side)
            valid_order_type = validate_order_type(order_type)
            valid_quantity = validate_quantity(quantity)
            valid_price = validate_price(price, valid_order_type)
            
            # 2. Build Payload
            params: Dict[str, Any] = {
                "symbol": valid_symbol,
                "side": valid_side,
                "type": valid_order_type,
                "quantity": valid_quantity,
            }
            
            if valid_order_type == "LIMIT":
                params["price"] = valid_price
                params["timeInForce"] = "GTC"  # Good Till Cancelled is required for default LIMIT orders
                
            logger.info("Initiating order placement...")
            logger.info(f"Target: {valid_side} {valid_quantity} {valid_symbol} @ {valid_order_type} " + 
                        (f"{valid_price}" if valid_price else "Market Price"))
            
            # 3. Execution
            response = self.client.request(
                method="POST",
                endpoint="/fapi/v1/order",
                signed=True,
                params=params
            )
            
            # 4. Result Parsing
            result = {
                "orderId": response.get("orderId"),
                "status": response.get("status"),
                "executedQty": response.get("executedQty"),
                "avgPrice": response.get("avgPrice")
            }
            
            logger.info(f"Order Placed Successfully! ID: {result['orderId']}, Status: {result['status']}")
            return result
            
        except ValidationError as e:
            logger.error(f"Validation Failed: {e}")
            return None
        except BinanceAPIError as e:
            logger.error(f"Binance API Rejected Request: {e}")
            logger.debug("API Error Stack Trace", exc_info=True)
            return None
        except BinanceNetworkError as e:
            logger.error(f"Network Failure: {e}")
            logger.debug("Network Error Stack Trace", exc_info=True)
            return None
        except Exception as e:
            logger.critical(f"Unexpected System Error: {e}")
            logger.debug("Critical Error Stack Trace", exc_info=True)
            return None
