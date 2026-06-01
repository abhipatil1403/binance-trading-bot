# Binance Futures Testnet Trading Bot

A clean, structured, and production-ready Python trading bot designed to interact with the Binance USDT-M Futures Testnet. Built as part of the technical task for Primetrade.ai.

## Features Included
- **Core Requirements:**
  - Place `MARKET` and `LIMIT` orders (both `BUY` and `SELL` sides).
  - CLI argument validation for all parameters.
  - Separate client, business logic, and CLI layers.
  - Logging of API requests, responses, and errors to `logs/trading_bot.log`.
  - Proper exception handling for invalid inputs, API failures, and network timeouts.
- **Bonus Features Implemented:**
  - **Third Order Type:** Added support for `STOP_MARKET` orders (triggers a market order when the `stopPrice` is crossed).
  - **Enhanced CLI UX:** Interactive setup menus (using `questionary` and `rich`) that run automatically if you do not pass arguments via command-line flags. Includes beautiful tables, panels, and clear success/failure receipts.

---

## Project Structure
```
trading_bot/
  bot/
    __init__.py
    client.py          # Binance client wrapper with request signing & time synchronization
    orders.py          # Core order payload preparation and dispatcher
    validators.py      # Input validator functions
    logging_config.py  # Structured file & console logging
  cli.py               # Application entry point (Argparse CLI + Interactive fallback)
  README.md            # Setup and instructions
  requirements.txt     # Python dependencies
  logs/
    trading_bot.log    # Order request/response history (automatically created)
```

---

## Setup Instructions

### 1. Prerequisites
Ensure you have Python 3.8+ installed on your machine.

### 2. Clone/Extract the Project
Ensure all files are placed in your working directory.

### 3. Setup Virtual Environment & Install Dependencies
Run the following commands in your terminal:

```bash
# Create a virtual environment
python -m venv venv

# Activate the virtual environment
# On Windows (PowerShell):
venv\Scripts\Activate.ps1
# On Windows (cmd):
venv\Scripts\activate.bat
# On macOS/Linux:
source venv/bin/activate

# Install required dependencies
pip install -r requirements.txt
```

### 4. Configure Binance Futures Testnet Credentials
Create a `.env` file in the root directory:
```env
BINANCE_API_KEY=your_testnet_api_key
BINANCE_API_SECRET=your_testnet_api_secret
```
*Note: If no credentials are found in the `.env` file when running the bot, the interactive CLI will prompt you to enter them and automatically generate this file for you.*

---

## How to Run & Examples

You can run the bot in two modes: **Command Line Arguments** or **Interactive Menu Mode**.

### Mode A: Command Line Arguments
Directly execute orders by specifying the parameters as flags:

#### 1. Place a MARKET BUY Order:
```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

#### 2. Place a LIMIT SELL Order:
```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 98000
```

#### 3. Place a STOP_MARKET BUY Order (Bonus Order Type):
```bash
python cli.py --symbol BTCUSDT --side BUY --type STOP_MARKET --quantity 0.001 --stop-price 97000
```

### Mode B: Interactive UX (Bonus Feature)
Simply run the script without any parameters. It will open an interactive prompt asking for each option:
```bash
python cli.py
```

---

## Log Files
All API requests, response status codes, raw response bodies, and validation errors are logged to `logs/trading_bot.log`. 
Example output structure inside the log file:
```log
[2026-06-01 22:15:30,123] INFO [client.py:27]: Synchronized with Binance Futures server. Local time offset: 4ms
[2026-06-01 22:15:32,456] INFO [client.py:53]: API Request: POST /fapi/v1/order - Params: {'symbol': 'BTCUSDT', 'side': 'BUY', 'type': 'MARKET', 'quantity': 0.001, 'timestamp': 1717278332450}
[2026-06-01 22:15:33,102] INFO [client.py:64]: API Response Status: 200
```
