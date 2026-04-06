import time
import requests
import os
import logging
from datetime import datetime
from colorama import Fore, Style, init

# Initialize Colorama
init(autoreset=True)

# --- LOGGING SETUP ---
# This saves alerts to a file named 'alerts.log' continuously
logging.basicConfig(
    filename='alerts.log',
    level=logging.INFO,
    format='%(asctime)s | %(levelname)s | %(message)s'
)

# --- CONFIGURATION ---
COINS = ["bitcoin", "ethereum", "solana"]
CURRENCY = "usd"
CRASH_THRESHOLD_PERCENT = 0.4
RSI_OVERBOUGHT = 70
RSI_PERIOD = 14
CHECK_INTERVAL = 60

def log_event(level, message):
    """Logs to BOTH console and file."""
    if "WARNING" in level:
        print(f"{Fore.YELLOW}[WARNING] {message}")
        logging.warning(message)
    elif "CRASH" in level:
        print(f"{Fore.RED}{Style.BRIGHT}[CRASH] {message}")
        logging.error(message)
    else:
        print(f"{Fore.WHITE}[MONITOR] {message}")
        logging.info(message)

def fetch_historical_prices(coin):
    # ... (existing function)
    url = f"https://api.coingecko.com/api/v3/coins/{coin}/market_chart?vs_currency={CURRENCY}&days=1"
    try:
        response = requests.get(url, timeout=10)
        data = response.json()
        return [p[1] for p in data['prices']]
    except Exception: return []

def calculate_rsi(prices, period=14):
    # ... (existing function)
    if len(prices) < period + 1: return 50
    deltas = [prices[i+1] - prices[i] for i in range(len(prices)-1)]
    gains = [d if d > 0 else 0 for d in deltas]
    losses = [-d if d < 0 else 0 for d in deltas]
    avg_gain = sum(gains[-period:]) / period
    avg_loss = sum(losses[-period:]) / period
    if avg_loss == 0: return 100
    return 100 - (100 / (1 + (avg_gain / avg_loss)))

def send_alert(title, message):
    os.system(f'notify-send "{title}" "{message}"')

def monitor_crypto():
    print(f"\n{Fore.CYAN}{Style.BRIGHT}--- CRYPTO SENTINEL ENGINE: CONTINUOUS MODE ---")
    print(f"System logic: Monitoring {', '.join(COINS)} every {CHECK_INTERVAL}s")
    print(f"File Output: alerts.log (Persistent History)\n")
    
    last_prices = {coin: None for coin in COINS}

    while True:
        try:
            for coin in COINS:
                current_data = requests.get(f"https://api.coingecko.com/api/v3/simple/price?ids={coin}&vs_currencies={CURRENCY}").json()
                curr_price = current_data[coin][CURRENCY]
                
                history = fetch_historical_prices(coin)
                rsi = calculate_rsi(history, RSI_PERIOD)
                timestamp = datetime.now().strftime("%H:%M:%S")

                # 1. Prior Warning (Overbought)
                if rsi > RSI_OVERBOUGHT:
                    msg = f"{coin.upper()} is OVERBOUGHT (RSI: {rsi:.2f}). Probability of downfall is high."
                    send_alert("⚠️ PRIOR WARNING ⚠️", msg)
                    log_event("WARNING", msg)

                # 2. Crash Alert (Rapid Drop)
                if last_prices[coin]:
                    change = ((curr_price - last_prices[coin]) / last_prices[coin]) * 100
                    if change <= -CRASH_THRESHOLD_PERCENT:
                        msg = f"{coin.upper()} CRASH DETECTED: {change:.2f}% drop in 60s! Price: ${curr_price}"
                        send_alert("🆘 CRASH ALERT 🆘", msg)
                        log_event("CRASH", msg)
                    else:
                        print(f"[{timestamp}] {coin.upper()}: ${curr_price} (RSI: {rsi:.2f})")

                last_prices[coin] = curr_price
                time.sleep(2) # Prevent API rate limits

            time.sleep(CHECK_INTERVAL)

        except Exception as e:
            print(f"{Fore.RED}[SYSTEM ERROR] {e}. Retrying in 30s...")
            time.sleep(30)

if __name__ == "__main__":
    monitor_crypto()

# Thresholds for "Prior Notification"
CRASH_THRESHOLD_PERCENT = 0.4  # Alert if price drops > 0.4% in 1 minute
RSI_OVERBOUGHT = 70            # Prior Warning if RSI > 70 (Market overheated)
RSI_PERIOD = 14               # Standards for RSI calculation
CHECK_INTERVAL = 60           # Check every 60 seconds

def fetch_historical_prices(coin):
    """Fetch last 24 hours of data for RSI calculation."""
    url = f"https://api.coingecko.com/api/v3/coins/{coin}/market_chart?vs_currency={CURRENCY}&days=1"
    try:
        response = requests.get(url, timeout=10)
        data = response.json()
        # Extract prices from the list of [timestamp, price]
        return [p[1] for p in data['prices']]
    except Exception as e:
        return []

def calculate_rsi(prices, period=14):
    """Calculates the Relative Strength Index (RSI)."""
    if len(prices) < period + 1:
        return 50 # Default neutral RSI
        
    deltas = [prices[i+1] - prices[i] for i in range(len(prices)-1)]
    gains = [d if d > 0 else 0 for d in deltas]
    losses = [-d if d < 0 else 0 for d in deltas]
    
    avg_gain = sum(gains[-period:]) / period
    avg_loss = sum(losses[-period:]) / period
    
    if avg_loss == 0: return 100
    
    rs = avg_gain / avg_loss
    return 100 - (100 / (1 + rs))

def send_alert(title, message):
    """Sends a desktop notification (Linux specific)."""
    os.system(f'notify-send "{title}" "{message}"')
    print(f"{Fore.MAGENTA}[NOTIFIED] {title}: {message}")

def monitor_crypto():
    print(f"{Fore.CYAN}{Style.BRIGHT}--- CRYPTO DOWNFALL SENTINEL v1.5 ---")
    print(f"{Fore.CYAN}Prior Warning Mode: ACTIVE (RSI Monitoring)\n")

    # Store last prices to detect sudden drops
    last_prices = {coin: None for coin in COINS}

    while True:
        for coin in COINS:
            # 1. Fetch Real-time and Historical Data
            current_data = requests.get(f"https://api.coingecko.com/api/v3/simple/price?ids={coin}&vs_currencies={CURRENCY}").json()
            curr_price = current_data[coin][CURRENCY]
            
            # Fetch history for RSI (only every few minutes to save API hits)
            history = fetch_historical_prices(coin)
            rsi = calculate_rsi(history, RSI_PERIOD)
            
            timestamp = datetime.now().strftime("%H:%M:%S")

            # 2. "PRIOR NOTIFICATION" Logic (RSI-based)
            if rsi > RSI_OVERBOUGHT:
                msg = f"{coin.upper()} is OVERBOUGHT (RSI: {rsi:.2f}). Downfall likely soon!"
                send_alert("⚠️ PRIOR WARNING ⚠️", msg)
                print(f"{Fore.YELLOW}[WARNING] {msg}")

            # 3. "CRASH ALERT" Logic (Sudden Drop)
            if last_prices[coin]:
                change = ((curr_price - last_prices[coin]) / last_prices[coin]) * 100
                if change <= -CRASH_THRESHOLD_PERCENT:
                    msg = f"{coin.upper()} dropped {change:.2f}% in 60s! Initializing emergency alert."
                    send_alert("🆘 CRASH ALERT 🆘", msg)
                    print(f"{Fore.RED}{Style.BRIGHT}[CRASH] {msg}")
                else:
                    status = f"{Fore.GREEN}Stable" if change >= 0 else f"{Fore.WHITE}Oscillating"
                    print(f"[{timestamp}] {coin.upper()}: ${curr_price} (RSI: {rsi:.2f}) - {status}")

            last_prices[coin] = curr_price
            time.sleep(2) # Small delay between coins

        time.sleep(CHECK_INTERVAL)

if __name__ == "__main__":
    monitor_crypto()
