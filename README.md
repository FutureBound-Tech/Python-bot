# 🛡️ Crypto Downfall Sentinel (Early Warning System)

A Python-based specialized software application designed to provide **Prior Notifications** and real-time alerts regarding cryptocurrency market crashes.

## 🚀 The "Prior Notification" Logic
Unlike standard price trackers that tell you *after* a coin has crashed, this system uses **Technical Analysis** to predict potential downfalls.

### 1. RSI (Relative Strength Index) - The Leading Indicator
The bot calculates the RSI based on the last 24 hours of trading. 
- **RSI > 70 (Overbought):** The bot identifies that the price is artificially high and sends a **Prior Warning** that a correction (downfall) is likely to happen soon.

### 2. Velocity Tracking (Flash Crash Detection)
The bot monitors the price every 60 seconds.
- **Drop > 0.4% in 60s:** If the "velocity" of the price movement turns sharply negative, an **Emergency Alert** is triggered instantly.

## 🛠️ Features
- **Real-time Monitoring:** Tracks BTC, ETH, and SOL (customizable).
- **Desktop Notifications:** Native Linux alerts via `notify-send`.
- **RSI Analysis:** Intelligent trend detection.
- **Color-coded Console:** Visual feedback for market status.

## 📦 Installation & Setup

1. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the Application:**
   ```bash
   python main.py
   ```

## 🎓 College Project Context (JECRC)
This project demonstrates:
- **API Integration:** Using CoinGecko's REST API.
- **Data Science:** Calculating financial indicators (RSI).
- **Concurrency:** Real-time polling and timing logic.
- **User Experience:** Proactive vs. Reactive notification systems.
# Python-bot
# Python-bot
# Python-bot
