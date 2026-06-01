import os
import sys
import argparse
from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

# Add local paths and load env
load_dotenv()

from bot.logging_config import setup_logging, logger
from bot.validators import validate_order_params
from bot.client import BinanceFuturesClient, BinanceAPIException, BinanceNetworkException
from bot.orders import place_futures_order

console = Console()

def print_banner():
    console.print(Panel.fit(
        "[bold cyan]⚡ Binance USDT-M Futures Testnet Trading Bot ⚡[/bold cyan]\n"
        "[dim]A clean, production-ready CLI for executing futures orders[/dim]",
        border_style="cyan"
    ))

def load_credentials() -> tuple[str, str]:
    """Loads API key and secret from environment or prompts the user."""
    api_key = os.getenv("BINANCE_API_KEY")
    api_secret = os.getenv("BINANCE_API_SECRET")
    
    if not api_key or not api_secret:
        console.print("[yellow]⚠️  Binance Futures Testnet API Credentials not found in environment or .env file.[/yellow]")
        console.print("[cyan]Please enter your credentials below (they will be saved to a local .env file):[/cyan]")
        
        api_key = input("Enter API Key: ").strip()
        api_secret = input("Enter API Secret: ").strip()
        
        if not api_key or not api_secret:
            console.print("[red]❌ Error: Both API Key and Secret are required to proceed.[/red]")
            sys.exit(1)
            
        # Write to .env file
        with open(".env", "w") as f:
            f.write(f"BINANCE_API_KEY={api_key}\n")
            f.write(f"BINANCE_API_SECRET={api_secret}\n")
        console.print("[green]✅ Credentials successfully saved to .env file.[/green]\n")
        
    return api_key, api_secret

def run_interactive() -> dict:
    """Prompt user interactively to collect order details."""
    try:
        import questionary
        use_questionary = True
    except ImportError:
        use_questionary = False

    if use_questionary:
        console.print("\n[bold]--- Interactive Order Configurator ---[/bold]")
        symbol = questionary.text("Enter symbol (e.g., BTCUSDT):", default="BTCUSDT").ask()
        side = questionary.select("Select order side:", choices=["BUY", "SELL"]).ask()
        order_type = questionary.select("Select order type:", choices=["MARKET", "LIMIT", "STOP_MARKET"]).ask()
        quantity = questionary.text("Enter quantity:").ask()
        
        price = None
        if order_type == "LIMIT":
            price = questionary.text("Enter price:").ask()
            
        stop_price = None
        if order_type == "STOP_MARKET":
            stop_price = questionary.text("Enter stop price:").ask()
    else:
        # Standard input fallback
        console.print("\n[bold]--- Interactive Order Configurator ---[/bold]")
        symbol = input("Enter symbol (e.g., BTCUSDT) [BTCUSDT]: ").strip() or "BTCUSDT"
        side = input("Enter side (BUY/SELL): ").strip().upper()
        order_type = input("Enter order type (MARKET/LIMIT/STOP_MARKET) [MARKET]: ").strip().upper() or "MARKET"
        quantity = input("Enter quantity: ").strip()
        
        price = None
        if order_type == "LIMIT":
            price = input("Enter price: ").strip()
            
        stop_price = None
        if order_type == "STOP_MARKET":
            stop_price = input("Enter stop price: ").strip()

    return {
        "symbol": symbol,
        "side": side,
        "type": order_type,
        "quantity": quantity,
        "price": price,
        "stop_price": stop_price
    }

def print_receipt(summary: dict, response: dict):
    """Prints a beautiful formatted trading receipt."""
    # Summary of Request
    req_table = Table(title="📋 Order Request Summary", show_header=True, header_style="bold magenta")
    req_table.add_column("Parameter", style="cyan")
    req_table.add_column("Value", style="green")
    
    req_table.add_row("Symbol", summary["symbol"])
    req_table.add_row("Side", summary["side"])
    req_table.add_row("Order Type", summary["type"])
    req_table.add_row("Quantity", str(summary["quantity"]))
    if summary.get("price"):
        req_table.add_row("Price", str(summary["price"]))
    if summary.get("stop_price"):
        req_table.add_row("Stop Price", str(summary["stop_price"]))
        
    console.print(req_table)
    console.print()

    # Response details
    resp_table = Table(title="🤖 Binance Futures Response Details", show_header=True, header_style="bold green")
    resp_table.add_column("Key", style="cyan")
    resp_table.add_column("Value", style="yellow")
    
    # Standard responses
    resp_table.add_row("Order ID", str(response.get("orderId")))
    resp_table.add_row("Client Order ID", str(response.get("clientOrderId")))
    resp_table.add_row("Status", str(response.get("status")))
    resp_table.add_row("Executed Qty", str(response.get("executedQty")))
    resp_table.add_row("Average Price", str(response.get("avgPrice", "N/A")))
    resp_table.add_row("Cumulative Quote Qty", str(response.get("cumQuote")))
    resp_table.add_row("Time in Force", str(response.get("timeInForce", "N/A")))

    console.print(resp_table)
    
    console.print(Panel(
        f"[bold green]✔ Success![/bold green] Order placed successfully.\n"
        f"Order ID: [bold yellow]{response.get('orderId')}[/bold yellow] | Status: {response.get('status')}",
        border_style="green"
    ))

def main():
    setup_logging()
    print_banner()

    parser = argparse.ArgumentParser(description="Binance Futures Testnet Trading Bot")
    parser.add_argument("--symbol", type=str, help="Trading symbol (e.g. BTCUSDT)")
    parser.add_argument("--side", type=str, choices=["BUY", "SELL"], help="Order side (BUY or SELL)")
    parser.add_argument("--type", type=str, choices=["MARKET", "LIMIT", "STOP_MARKET"], help="Order type")
    parser.add_argument("--quantity", type=str, help="Order quantity")
    parser.add_argument("--price", type=str, help="Order price (required for LIMIT)")
    parser.add_argument("--stop-price", type=str, help="Stop price (required for STOP_MARKET)")
    parser.add_argument("--interactive", action="store_true", help="Launch interactive menu mode")

    args = parser.parse_args()

    # Decide if we run in interactive mode
    is_interactive = args.interactive or not (args.symbol and args.side and args.type and args.quantity)

    if is_interactive:
        params = run_interactive()
    else:
        params = {
            "symbol": args.symbol,
            "side": args.side,
            "type": args.type,
            "quantity": args.quantity,
            "price": args.price,
            "stop_price": args.stop_price
        }

    # Validate parameters
    ok, validated, err_msg = validate_order_params(
        symbol=params["symbol"],
        side=params["side"],
        order_type=params["type"],
        quantity=params["quantity"],
        price=params["price"],
        stop_price=params["stop_price"]
    )

    if not ok:
        console.print(f"\n[red]❌ Validation Error: {err_msg}[/red]")
        logger.error(f"Input validation failure: {err_msg}")
        sys.exit(1)

    # Initialize client
    api_key, api_secret = load_credentials()
    
    console.print("\n[yellow]⏳ Initializing client and executing order...[/yellow]")
    
    try:
        client = BinanceFuturesClient(api_key=api_key, api_secret=api_secret)
        
        response = place_futures_order(
            client=client,
            symbol=validated["symbol"],
            side=validated["side"],
            order_type=validated["type"],
            quantity=validated["quantity"],
            price=validated.get("price"),
            stop_price=validated.get("stopPrice")
        )
        
        print_receipt(validated, response)
        
    except BinanceAPIException as e:
        console.print(f"\n[red]❌ Binance API Error (Code {e.code}): {e.message}[/red]")
        sys.exit(1)
    except BinanceNetworkException as e:
        console.print(f"\n[red]❌ Network Error: {e}[/red]")
        sys.exit(1)
    except Exception as e:
        console.print(f"\n[red]❌ Unexpected Error: {e}[/red]")
        sys.exit(1)

if __name__ == "__main__":
    main()
