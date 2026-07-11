"""
Entry point for the Binance Futures Testnet Trading Bot.
Provides a clean CLI interface using argparse.
"""
import sys
import argparse
from bot.orders import OrderManager

def main() -> int:
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Professional CLI Bot for Binance Futures Testnet (USDT-M)",
        formatter_class=argparse.RawTextHelpFormatter
    )
    
    parser.add_argument(
        "--symbol",
        type=str,
        required=True,
        help="Trading symbol e.g., BTCUSDT"
    )
    
    parser.add_argument(
        "--side",
        type=str,
        choices=["BUY", "SELL", "buy", "sell"],
        required=True,
        help="Order side: BUY or SELL"
    )
    
    parser.add_argument(
        "--type",
        dest="order_type",
        type=str,
        choices=["MARKET", "LIMIT", "market", "limit"],
        required=True,
        help="Order type: MARKET or LIMIT"
    )
    
    parser.add_argument(
        "--quantity",
        type=float,
        required=True,
        help="Order quantity in base asset"
    )
    
    parser.add_argument(
        "--price",
        type=float,
        required=False,
        help="Order price (Required if type is LIMIT)"
    )

    args = parser.parse_args()

    # Print Clean ASCII Summary Header
    print("\n" + "=" * 55)
    print(" Binance Futures Testnet CLI ".center(55, "="))
    print("=" * 55)
    print(f" Request Type : {args.order_type.upper()} {args.side.upper()}")
    print(f" Symbol       : {args.symbol.upper()}")
    print(f" Quantity     : {args.quantity}")
    if args.order_type.upper() == "LIMIT":
        print(f" Target Price : {args.price}")
    print("-" * 55)

    # Initialize business logic layer
    manager = OrderManager()
    
    # Place order
    result = manager.place_order(
        symbol=args.symbol,
        side=args.side,
        order_type=args.order_type,
        quantity=args.quantity,
        price=args.price
    )
    
    # Output Final Result Cleanly
    print("-" * 55)
    if result:
        print("[SUCCESS] Order Execution Completed.")
        print(f"  Order ID     : {result.get('orderId')}")
        print(f"  Status       : {result.get('status')}")
        print(f"  Executed Qty : {result.get('executedQty')}")
        print(f"  Avg Price    : {result.get('avgPrice')}")
        print("=" * 55 + "\n")
        return 0
    else:
        print("[FAILURE] Order Execution Failed.")
        print("Please check 'bot.log' for detailed diagnostics.")
        print("=" * 55 + "\n")
        return 1

if __name__ == "__main__":
    sys.exit(main())
