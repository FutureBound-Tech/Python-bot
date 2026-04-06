import time
import requests
import threading
import logging
from datetime import datetime
from plyer import notification

# Configure basic logging
logging.basicConfig(
    filename='crypto_sentinel.log',
    level=logging.INFO,
    format='%(asctime)s | %(levelname)s | %(message)s'
)

class CryptoSentinel:
    def __init__(self):
        self.running = False
        self.coins = []
        self.currency = "usd"
        self.crash_threshold_percent = 0.4
        self.rsi_overbought = 70
        self.rsi_period = 14
        self.check_interval = 15      # Reduced from 60 to 15
        self.demo_mode = False
        self.log_callback = None # To send logs back to GUI if needed

    def set_demo_mode(self, is_demo):
        """Enable hyper-sensitive thresholds for college project presentations."""
        self.demo_mode = is_demo
        if is_demo:
            self.crash_threshold_percent = 0.01  # extremely tiny drop
            self.rsi_overbought = 30             # practically always true
            self.check_interval = 5              # extremely fast checks
            self._log("INFO", "DEMO MODE ENABLED: Engine is hyper-sensitive & ultra-fast (5s).")
        else:
            self.crash_threshold_percent = 0.4
            self.rsi_overbought = 70
            self.check_interval = 15             # 15 seconds normally
            self._log("INFO", "DEMO MODE OFF: Engine using real-world thresholds (15s).")

    def set_coins(self, coins_list):
        """Update the list of coins to monitor."""
        self.coins = coins_list

    def set_log_callback(self, callback):
        """Set a GUI callback to display messages."""
        self.log_callback = callback

    def _log(self, level, message):
        """Log to file and optionally to GUI callback."""
        if "WARNING" in level:
            logging.warning(message)
        elif "CRASH" in level:
            logging.error(message)
        else:
            logging.info(message)
            
        if self.log_callback:
            timestamp = datetime.now().strftime("%H:%M:%S")
            self.log_callback(f"[{timestamp}] {message}")

    def _send_notification(self, title, message):
        """Send native OS notifications (Windows/Linux/Mac)."""
        try:
            notification.notify(
                title=title,
                message=message,
                app_name="Crypto Sentinel",
                timeout=10  # Seconds to show the toast
            )
        except Exception as e:
            self._log("ERROR", f"Notification failed: {e}")

    def _fetch_historical_prices(self, coin):
        """Fetch last 24 hours of data for RSI calculation."""
        url = f"https://api.coingecko.com/api/v3/coins/{coin}/market_chart?vs_currency={self.currency}&days=1"
        try:
            response = requests.get(url, timeout=10)
            data = response.json()
            return [p[1] for p in data.get('prices', [])]
        except Exception: 
            return []

    def _calculate_rsi(self, prices):
        """Calculate the Relative Strength Index (RSI)."""
        if len(prices) < self.rsi_period + 1: return 50
        deltas = [prices[i+1] - prices[i] for i in range(len(prices)-1)]
        gains = [d if d > 0 else 0 for d in deltas]
        losses = [-d if d < 0 else 0 for d in deltas]
        
        avg_gain = sum(gains[-self.rsi_period:]) / self.rsi_period
        avg_loss = sum(losses[-self.rsi_period:]) / self.rsi_period
        
        if avg_loss == 0: return 100
        rs = avg_gain / avg_loss
        return 100 - (100 / (1 + rs))

    def start(self):
        """Start the monitoring thread."""
        if self.running:
            return
            
        if not self.coins:
            self._log("INFO", "No coins selected to monitor.")
            return

        self.running = True
        self._log("INFO", f"Starting background sentinel for: {', '.join([c.capitalize() for c in self.coins])}")
        
        self.monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self.monitor_thread.start()

    def stop(self):
        """Stop the monitoring thread."""
        self.running = False
        self._log("INFO", "Stopping background sentinel...")

    def _monitor_loop(self):
        """The core monitoring loop that runs in the background."""
        last_prices = {coin: None for coin in self.coins}

        while self.running:
            try:
                for coin in self.coins:
                    if not self.running: return # Exit early if stopped

                    # Fetch Data
                    url = f"https://api.coingecko.com/api/v3/simple/price?ids={coin}&vs_currencies={self.currency}"
                    current_data = requests.get(url, timeout=10).json()
                    
                    if coin not in current_data:
                        continue
                        
                    curr_price = current_data[coin][self.currency]
                    history = self._fetch_historical_prices(coin)
                    rsi = self._calculate_rsi(history)

                    # 1. Prior Warning (Overbought)
                    if rsi > self.rsi_overbought:
                        msg = f"{coin.capitalize()} is OVERBOUGHT (RSI: {rsi:.2f}). Downfall extremely likely."
                        self._log("WARNING", f"PRIOR WARNING: {msg}")
                        self._send_notification("⚠️ Crypto Prior Warning", msg)

                    # 2. Crash Alert (Rapid Drop)
                    if last_prices[coin] is not None:
                        change = ((curr_price - last_prices[coin]) / last_prices[coin]) * 100
                        if change <= -self.crash_threshold_percent:
                            msg = f"{coin.capitalize()} dropped {abs(change):.2f}% rapidly! Price: ${curr_price:,.2f}"
                            self._log("CRASH", f"CRASH ALERT: {msg}")
                            self._send_notification("🆘 Crypto Crash Alert", msg)
                        else:
                            # Standard healthy log on subsequent passes
                            self._log("INFO", f"{coin.capitalize()}: ${curr_price:,.2f} | RSI: {rsi:.2f}")
                    else:
                        # Standard healthy log on FIRST pass
                        self._log("INFO", f"{coin.capitalize()}: ${curr_price:,.2f} | RSI: {rsi:.2f} (Initial Data)")

                    last_prices[coin] = curr_price
                    time.sleep(2) # Avoid rate limits between coin checks

                if self.running:
                    # Sleep for the check interval, but check self.running frequently
                    for _ in range(self.check_interval):
                        if not self.running: break
                        time.sleep(1)

            except Exception as e:
                self._log("ERROR", f"Network/API Error: {e}. Retrying soon...")
                for _ in range(15):
                    if not self.running: break
                    time.sleep(1)
