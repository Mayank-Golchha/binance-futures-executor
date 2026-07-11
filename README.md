# Binance Futures Testnet Trading Bot

A professional, production-ready Python command-line application for interacting with the Binance Futures Testnet (USDT-M). Built with clean architecture, strict type validation, and robust error handling.

## Features

- Complete REST separation: The application strictly isolates business logic from the network client and CLI layers.
- Robust Error Handling: Granular exception trapping for Binance API errors, including custom handling for HTTP 429 (Rate Limit Exceeded) responses with automatic exponential backoff. 
- Input Validation: Strict parameter validation intercepts malformed queries locally, preserving rate limit allowances.
- Structured Logging: Dual-layer logging system that outputs clean, summarized updates to the console while simultaneously persisting exhaustive debugging information, full stack traces, and API payloads to a local `bot.log` file (with credentials sanitized).
- Resource Transparency: Tracks and logs `X-MBX-USED-WEIGHT` header metrics automatically.

## Project Structure

```text
trading_bot/
├── bot/
│   ├── __init__.py           # Package namespace
│   ├── client.py             # Network transport layer (HTTP, auth, signing, retry logic)
│   ├── logging_config.py     # Centralized formatter configuration (stdout & file)
│   ├── orders.py             # Business layer bridging validation and endpoints
│   └── validators.py         # Type, value, and schema validation
├── cli.py                    # argparse-based Command Line interface handler
└── requirements.txt          # Python dependencies
```

## Setup Instructions

### 1. Requirements

Ensure you have Python 3.8+ installed on your system.

### 2. Installation

Navigate to the project directory and install the necessary dependencies via pip:

```bash
cd trading_bot
python -m pip install -r requirements.txt
```

### 3. Configuration

The application requires your Binance Testnet API keys to authenticate private requests (like placing an order). You must export them as environment variables.

For Windows (PowerShell):
```powershell
$env:BINANCE_API_KEY="your_api_key_here"
$env:BINANCE_API_SECRET="your_secret_key_here"
```

For Linux/macOS (Bash):
```bash
export BINANCE_API_KEY="your_api_key_here"
export BINANCE_API_SECRET="your_secret_key_here"
```

*Note: You can run the bot without these for public endpoints, but order placement requires them.*

## Usage Guide

The bot is executed via the `cli.py` file. It accepts various parameters to construct your layout. 

### Help Command
View all available parameters by passing the `--help` flag:
```bash
python cli.py --help
```

### Place a Market Order
To place a market order, you must supply the symbol, side, type, and quantity.
```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

### Place a Limit Order
For a limit order, the `--price` parameter is additionally required.
```bash
python cli.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.5 --price 3500.0
```

## Logging and Troubleshooting

When you execute an order, you will see a clean, abstracted ascii summary of your request and the final API status returned directly in your terminal.

Simultaneously, a highly detailed record is maintained in the `bot.log` file generated within the root directory. If a command fails, inspect this log file for complete HTTP response context, sanitized payloads, and stack traces.
