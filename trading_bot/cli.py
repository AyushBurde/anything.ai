"""
CLI entry point for the Binance Futures Testnet trading bot.

Provides a clean command-line interface using Click for:
  - Placing market, limit, and stop-limit orders
  - Checking account balance
  - Fetching current ticker price

Usage:
    python cli.py order --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
    python cli.py order --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 50000
    python cli.py order --symbol BTCUSDT --side BUY --type STOP --quantity 0.001 --price 50000 --stop-price 49000
    python cli.py price --symbol BTCUSDT
    python cli.py balance
"""

import os
import sys

import click
from dotenv import load_dotenv

from bot.client import BinanceClient, BinanceClientError, BinanceNetworkError
from bot.logging_config import setup_logging
from bot.orders import (
    format_order_request_summary,
    format_order_response,
    place_order,
)
from bot.validators import ValidationError, validate_order_params

# Load environment variables from .env file
load_dotenv()

# Initialize logging
logger = setup_logging()


def get_client() -> BinanceClient:
    """
    Create and return an authenticated BinanceClient.

    Reads API credentials from environment variables.
    Exits gracefully if credentials are missing.
    """
    api_key = os.getenv("BINANCE_API_KEY", "")
    api_secret = os.getenv("BINANCE_API_SECRET", "")

    if not api_key or api_key == "your_api_key_here":
        logger.error("BINANCE_API_KEY not set. Copy .env.example to .env and add your credentials.")
        click.echo("\n[ERROR] BINANCE_API_KEY not configured.")
        click.echo("   1. Copy .env.example to .env")
        click.echo("   2. Add your Binance Futures Testnet API key and secret")
        click.echo("   3. Get credentials at: https://testnet.binancefuture.com\n")
        sys.exit(1)

    if not api_secret or api_secret == "your_api_secret_here":
        logger.error("BINANCE_API_SECRET not set.")
        click.echo("\n[ERROR] BINANCE_API_SECRET not configured.\n")
        sys.exit(1)

    return BinanceClient(api_key, api_secret)


# ── CLI Group ───────────────────────────────────────────────────────────

@click.group()
@click.version_option(version="1.0.0", prog_name="Trading Bot")
def cli():
    """
    Binance Futures Testnet Trading Bot

    Place market, limit, and stop-limit orders on Binance Futures Testnet.

    \b
    Examples:
      python cli.py order --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
      python cli.py price --symbol BTCUSDT
      python cli.py balance
    """
    pass


# ── Order Command ───────────────────────────────────────────────────────

@cli.command()
@click.option("--symbol", "-s", required=True, help="Trading pair (e.g., BTCUSDT)")
@click.option("--side", "-S", required=True, type=click.Choice(["BUY", "SELL"], case_sensitive=False), help="Order side")
@click.option("--type", "-t", "order_type", required=True, type=click.Choice(["MARKET", "LIMIT", "STOP"], case_sensitive=False), help="Order type")
@click.option("--quantity", "-q", required=True, help="Order quantity")
@click.option("--price", "-p", default=None, help="Limit price (required for LIMIT and STOP orders)")
@click.option("--stop-price", default=None, help="Stop trigger price (required for STOP orders)")
def order(symbol, side, order_type, quantity, price, stop_price):
    """Place an order on Binance Futures Testnet."""

    click.echo("\n[*] Binance Futures Testnet Trading Bot\n")

    # ── Step 1: Validate inputs ──
    try:
        validated = validate_order_params(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
            stop_price=stop_price,
        )
    except ValidationError as exc:
        logger.error("Validation failed: %s", exc)
        click.echo(f"[ERROR] Validation Error: {exc}")
        sys.exit(1)

    # ── Step 2: Print request summary ──
    summary = format_order_request_summary(
        symbol=validated["symbol"],
        side=validated["side"],
        order_type=validated["order_type"],
        quantity=validated["quantity"],
        price=validated["price"],
        stop_price=validated["stop_price"],
    )
    click.echo(summary)

    # ── Step 3: Place the order ──
    client = get_client()

    try:
        response = place_order(
            client=client,
            symbol=validated["symbol"],
            side=validated["side"],
            order_type=validated["order_type"],
            quantity=validated["quantity"],
            price=validated["price"],
            stop_price=validated["stop_price"],
        )
    except BinanceClientError as exc:
        logger.error("Order failed (API error): %s", exc)
        click.echo(f"\n[ERROR] API Error: {exc.message} (code: {exc.code})")
        click.echo("   Check your parameters and try again.\n")
        sys.exit(1)
    except BinanceNetworkError as exc:
        logger.error("Order failed (network): %s", exc)
        click.echo(f"\n[ERROR] Network Error: {exc}")
        click.echo("   Check your internet connection and try again.\n")
        sys.exit(1)

    # ── Step 4: Print response ──
    formatted = format_order_response(response)
    click.echo(formatted)

    logger.info("Order command completed successfully.")


# ── Price Command ───────────────────────────────────────────────────────

@cli.command()
@click.option("--symbol", "-s", required=True, help="Trading pair (e.g., BTCUSDT)")
def price(symbol):
    """Get the current price of a trading pair."""

    click.echo(f"\n[*] Fetching price for {symbol.upper()}...\n")
    client = get_client()

    try:
        result = client.get_ticker_price(symbol.upper())
        click.echo(f"  Symbol : {result.get('symbol', 'N/A')}")
        click.echo(f"  Price  : {result.get('price', 'N/A')}")
        click.echo()
    except BinanceClientError as exc:
        logger.error("Price fetch failed: %s", exc)
        click.echo(f"[ERROR] {exc.message}\n")
        sys.exit(1)
    except BinanceNetworkError as exc:
        logger.error("Price fetch failed (network): %s", exc)
        click.echo(f"[ERROR] Network Error: {exc}\n")
        sys.exit(1)


# ── Balance Command ─────────────────────────────────────────────────────

@cli.command()
def balance():
    """Check your testnet account balances."""

    click.echo("\n[*] Fetching account balances...\n")
    client = get_client()

    try:
        account = client.get_account_info()
        assets = account.get("assets", [])

        # Show only assets with non-zero balance
        non_zero = [
            a for a in assets
            if float(a.get("walletBalance", "0")) > 0
        ]

        if not non_zero:
            click.echo("  No assets with balance found.\n")
            return

        click.echo(f"  {'Asset':<10} {'Wallet Balance':<20} {'Available':<20}")
        click.echo(f"  {'-'*10} {'-'*20} {'-'*20}")

        for asset in non_zero:
            click.echo(
                f"  {asset['asset']:<10} "
                f"{asset.get('walletBalance', '0'):<20} "
                f"{asset.get('availableBalance', '0'):<20}"
            )
        click.echo()

    except BinanceClientError as exc:
        logger.error("Balance fetch failed: %s", exc)
        click.echo(f"[ERROR] {exc.message}\n")
        sys.exit(1)
    except BinanceNetworkError as exc:
        logger.error("Balance fetch failed (network): %s", exc)
        click.echo(f"[ERROR] Network Error: {exc}\n")
        sys.exit(1)


# ── Entry Point ─────────────────────────────────────────────────────────

if __name__ == "__main__":
    cli()
