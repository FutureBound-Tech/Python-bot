import time
import os
from colorama import Fore, Style, init

init(autoreset=True)

def simulate_demo():
    print(f"{Fore.CYAN}{Style.BRIGHT}--- CRYPTO DOWNFALL SENTINEL: LIVE DEMO ---")
    print(f"{Fore.WHITE}Status: Initializing indicators for BITCOIN...\n")
    time.sleep(2)

    # 1. Simulate the "Prior Warning" (RSI > 70)
    print(f"[{time.strftime('%H:%M:%S')}] BITCOIN: $68,450 (RSI: 78.42) - {Fore.YELLOW}OVERBOUGHT")
    print(f"{Fore.YELLOW}[ADVICE] Market is overheated. Sending PRIOR NOTIFICATION...")
    os.system('notify-send "⚠️ PRIOR WARNING ⚠️" "BITCOIN is OVERBOUGHT (RSI: 78). Downfall likely soon!"')
    time.sleep(4)

    # 2. Simulate the "Steady Market"
    print(f"[{time.strftime('%H:%M:%S')}] BITCOIN: $68,430 (RSI: 77.10) - {Fore.WHITE}Oscillating")
    time.sleep(3)

    # 3. Simulate the "CRASH ALERT" (Rapid Drop)
    print(f"\n{Fore.RED}{Style.BRIGHT}[!!!] SUDDEN MARKET VOLATILITY DETECTED [!!!]")
    time.sleep(1)
    print(f"[{time.strftime('%H:%M:%S')}] BITCOIN: $67,950 (Drop: -0.71% in 30s) - {Fore.RED}CRASHING")
    os.system('notify-send "🆘 CRASH ALERT 🆘" "BITCOIN dropped 0.71% rapidly! Initializing emergency alert."')
    
    print(f"\n{Fore.GREEN}{Style.BRIGHT}--- DEMO COMPLETED SUCCESSFULLY ---")
    print(f"Notice how the 'Prior Warning' came BEFORE the 'Crash Alert'. That is the key feature!")

if __name__ == "__main__":
    simulate_demo()
