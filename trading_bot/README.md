# 🤖 Binance Futures Testnet Trading Bot

A Python CLI application for placing **Market**, **Limit**, and **Stop-Limit** orders on the [Binance Futures Testnet](https://testnet.binancefuture.com) (USDT-M).

## Features

- ✅ Place **Market** orders (instant execution at current price)
- ✅ Place **Limit** orders (execute at specified price)
- ✅ Place **Stop-Limit** orders (trigger at stop price, execute at limit price) — *bonus*
- ✅ Support for **BUY** and **SELL** sides
- ✅ Clean CLI with input validation and helpful error messages
- ✅ Structured logging to file + console
- ✅ Check live ticker prices
- ✅ Check account balances

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py          # Package init
│   ├── client.py            # Binance API client (auth, signing, HTTP)
│   ├── orders.py            # Order placement logic + formatting
│   ├── validators.py        # Input validation with clear error messages
│   └── logging_config.py    # Dual logging setup (file + console)
├── logs/                    # Auto-created log files
├── cli.py                   # CLI entry point (Click-based)
├── .env.example             # Template for API credentials
├── .gitignore
├── requirements.txt
└── README.md
```

## Setup

### 1. Prerequisites

- Python 3.8 or higher
- A Binance Futures Testnet account

### 2. Get API Credentials

1. Go to [https://testnet.binancefuture.com](https://testnet.binancefuture.com)
2. Register / log in with GitHub
3. Navigate to **API Key** section
4. Generate a new API key and secret
5. Copy both values

### 3. Install Dependencies

```bash
# Clone the repository
git clone https://github.com/AyushBurde/anything.ai.git
cd trading_bot

# Create a virtual environment (recommended)
python -m venv venv
source venv/bin/activate      # Linux/Mac
venv\Scripts\activate         # Windows

# Install dependencies
pip install -r requirements.txt
```

### 4. Configure API Credentials

```bash
# Copy the example env file
cp .env.example .env          # Linux/Mac
copy .env.example .env        # Windows

# Edit .env and add your credentials
BINANCE_API_KEY=your_actual_api_key
BINANCE_API_SECRET=your_actual_api_secret
```

## Usage

### Place a Market Order

```bash
python cli.py order --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

### Place a Limit Order

```bash
python cli.py order --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 100000
```

### Place a Stop-Limit Order (Bonus)

```bash
python cli.py order --symbol BTCUSDT --side BUY --type STOP --quantity 0.001 --price 50000 --stop-price 49500
```

### Check Current Price

```bash
python cli.py price --symbol BTCUSDT
```

### Check Account Balance

```bash
python cli.py balance
```

### Get Help

```bash
python cli.py --help
python cli.py order --help
```

## Example Output

### Market Order

```bash
$ python cli.py order --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

```
[*] Binance Futures Testnet Trading Bot

+----------------------------------------------+
|           ORDER REQUEST SUMMARY              |
+----------------------------------------------+

  Symbol        : BTCUSDT
  Side          : BUY
  Order Type    : MARKET
  Quantity      : 0.001

  Submitting to Binance Futures Testnet...

+----------------------------------------------+
|           ORDER RESPONSE DETAILS             |
+----------------------------------------------+

  Order ID      : 13040553169
  Symbol        : BTCUSDT
  Side          : BUY
  Type          : MARKET
  Status        : NEW
  Quantity      : 0.0010
  Executed Qty  : 0.0000
  Price         : 0.00
  Avg Price     : 0.00
  Stop Price    : 0.00
  Time In Force : GTC

  [OK] Order submitted successfully!
```

### Limit Order

```bash
$ python cli.py order --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 80000
```

```
[*] Binance Futures Testnet Trading Bot

+----------------------------------------------+
|           ORDER REQUEST SUMMARY              |
+----------------------------------------------+

  Symbol        : BTCUSDT
  Side          : SELL
  Order Type    : LIMIT
  Quantity      : 0.001
  Price         : 80000.0

  Submitting to Binance Futures Testnet...

+----------------------------------------------+
|           ORDER RESPONSE DETAILS             |
+----------------------------------------------+

  Order ID      : 13040553565
  Symbol        : BTCUSDT
  Side          : SELL
  Type          : LIMIT
  Status        : NEW
  Quantity      : 0.0010
  Executed Qty  : 0.0000
  Price         : 80000.00
  Avg Price     : 0.00
  Stop Price    : 0.00
  Time In Force : GTC

  [OK] Order submitted successfully!
```

## Logging

All API requests, responses, and errors are logged to files in the `logs/` directory:

```
logs/
├── market_order.log    # Log from MARKET BUY order
├── limit_order.log     # Log from LIMIT SELL order
└── price_check.log     # Log from price ticker check
```

Log entries include:
- Timestamps
- Log level (DEBUG/INFO/WARNING/ERROR)
- Module name
- Request parameters (signature excluded)
- Full API responses (order IDs, status)
- Error details

## Assumptions

1. **Testnet only** — This bot is configured exclusively for Binance Futures Testnet. Do NOT use with real credentials.
2. **USDT-M Futures** — Only USDT-margined futures contracts are supported.
3. **No position management** — The bot places individual orders; it does not manage open positions or implement trading strategies.
4. **Default time-in-force** — Limit and Stop-Limit orders use GTC (Good Till Cancelled).
5. **Minimum quantities** — Binance enforces minimum order quantities per symbol (e.g., 0.001 BTC). The bot validates for positive numbers but does not check exchange-specific minimums.

## Error Handling

The bot handles the following error scenarios:

| Error Type | Behavior |
|---|---|
| Missing API credentials | Clear setup instructions displayed |
| Invalid user input | Specific validation error message |
| Binance API error | Error code + message from API displayed |
| Network failure | Connection/timeout error with retry suggestion |
| Invalid JSON response | Graceful error with details logged |

## Tech Stack

- **Python 3.x** — Core language
- **requests** — HTTP client for REST API calls
- **click** — CLI framework with built-in validation
- **python-dotenv** — Environment variable management
- **HMAC-SHA256** — Request authentication (stdlib)
