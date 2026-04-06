import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox
from sentinel_engine import CryptoSentinel
import os

# --- PREDEFINED COINS (Top 30 popular coins on CoinGecko) ---
AVAILABLE_COINS = [
    "bitcoin", "ethereum", "tether", "binancecoin", "solana", 
    "ripple", "usdc", "cardano", "avalanche-2", "dogecoin", 
    "polkadot", "tron", "chainlink", "polygon", "shiba-inu",
    "litecoin", "bitcoin-cash", "uniswap", "cosmos", "monero",
    "stellar", "ethereum-classic", "aptos", "filecoin", "lido-dao",
    "arbitrum", "fetch-ai", "near", "vechain", "internet-computer"
]

class CryptoSentinelGUI(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Setup main window
        self.title("Crypto Downfall Sentinel - Prior Warning System")
        self.geometry("900x600")
        self.minsize(800, 500)
        
        # Configure grid system
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Initialize Sentinel Engine
        self.sentinel = CryptoSentinel()
        self.sentinel.set_log_callback(self.append_log)

        # State
        self.selected_coins = []
        self.checkboxes = []

        self.create_sidebar()
        self.create_main_content()

    def create_sidebar(self):
        """Creates the sidebar with coin selection."""
        self.sidebar_frame = ctk.CTkFrame(self, width=200, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, rowspan=2, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(2, weight=1) # Allow scrollable area to expand

        # Sidebar Title
        self.logo_label = ctk.CTkLabel(self.sidebar_frame, text="Select Coins\n(Max 10)", font=ctk.CTkFont(size=20, weight="bold"))
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 10))

        # Coin Selection Area (Scrollable)
        self.scrollable_coins = ctk.CTkScrollableFrame(self.sidebar_frame, width=180)
        self.scrollable_coins.grid(row=1, column=0, padx=10, pady=10, sticky="nsew")

        # Create checkboxes dynamically
        for idx, coin in enumerate(AVAILABLE_COINS):
            var = tk.StringVar(value="")
            cb = ctk.CTkCheckBox(
                self.scrollable_coins, 
                text=coin.replace('-', ' ').title(), 
                variable=var, 
                onvalue=coin, 
                offvalue="",
                command=self.on_checkbox_toggle
            )
            cb.grid(row=idx, column=0, padx=10, pady=5, sticky="w")
            self.checkboxes.append((cb, var))

        # Status indicator
        self.status_label = ctk.CTkLabel(self.sidebar_frame, text="0 / 10 Selected", font=ctk.CTkFont(size=12))
        self.status_label.grid(row=2, column=0, padx=20, pady=(10, 0), sticky="s")

        # Demo Mode Toggle
        self.demo_var = tk.BooleanVar(value=False)
        self.checkbox_demo = ctk.CTkCheckBox(
            self.sidebar_frame, 
            text="High Sensitivity\n(Demo Mode)", 
            variable=self.demo_var,
            text_color="yellow",
            font=ctk.CTkFont(weight="bold")
        )
        self.checkbox_demo.grid(row=3, column=0, padx=20, pady=20, sticky="s")

    def create_main_content(self):
        """Creates the main logging and control area."""
        self.main_frame = ctk.CTkFrame(self, corner_radius=10)
        self.main_frame.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")
        
        self.main_frame.grid_columnconfigure((0, 1), weight=1)
        self.main_frame.grid_rowconfigure(1, weight=1)

        # Header Details
        self.header_label = ctk.CTkLabel(
            self.main_frame, 
            text="Crypto Downfall Sentinel Engine", 
            font=ctk.CTkFont(size=24, weight="bold")
        )
        self.header_label.grid(row=0, column=0, columnspan=2, padx=20, pady=(20, 5))
        
        self.sub_label = ctk.CTkLabel(
            self.main_frame, 
            text="Provides 'Prior Notifications' via Technical Indicators (RSI) before a market crash.",
            text_color="gray"
        )
        self.sub_label.grid(row=0, column=0, columnspan=2, padx=20, pady=(35, 10))

        # Console Output Box
        self.console_textbox = ctk.CTkTextbox(self.main_frame, font=ctk.CTkFont(family="Consolas", size=13))
        self.console_textbox.grid(row=1, column=0, columnspan=2, padx=20, pady=10, sticky="nsew")
        self.console_textbox.insert("0.0", "--- SYSTEM IDLE ---\nPlease select up to 10 coins from the sidebar and click Start.\n\n")
        self.console_textbox.configure(state="disabled")

        # Controls
        self.btn_start = ctk.CTkButton(
            self.main_frame, 
            text="▶ Start Monitoring", 
            fg_color="green", hover_color="darkgreen",
            command=self.start_monitoring
        )
        self.btn_start.grid(row=2, column=0, padx=20, pady=20, sticky="ew")

        self.btn_stop = ctk.CTkButton(
            self.main_frame, 
            text="⏹ Stop", 
            fg_color="red", hover_color="darkred",
            state="disabled",
            command=self.stop_monitoring
        )
        self.btn_stop.grid(row=2, column=1, padx=10, pady=20, sticky="ew")

        self.btn_test_notif = ctk.CTkButton(
            self.main_frame, 
            text="🔔 Test Notification", 
            fg_color="gray", hover_color="darkgray",
            command=self.test_notification
        )
        self.btn_test_notif.grid(row=2, column=2, padx=10, pady=20, sticky="ew")

    def test_notification(self):
        """Send a test desktop notification to prove the system works."""
        from plyer import notification
        try:
            notification.notify(
                title="⚙️ System Test",
                message="Desktop notifications are working perfectly on this device!",
                app_name="Crypto Sentinel",
                timeout=5
            )
            self.append_log("--- SYSTEM NOTIFICATION TEST SUCCESSFUL ---")
        except Exception as e:
            self.append_log(f"--- SYSTEM NOTIFICATION ERROR: {e} ---")

    def on_checkbox_toggle(self):
        """Enforces the 'Max 10 coins' limit."""
        current_selection = [var.get() for cb, var in self.checkboxes if var.get() != ""]
        
        if len(current_selection) > 10:
            # Uncheck the last action by reverting
            for cb, var in self.checkboxes:
                if var.get() not in self.selected_coins:  # The one just clicked
                    cb.deselect()
            
            messagebox.showwarning("Limit Exceeded", "You can only select a maximum of 10 coins to monitor at once.")
            return

        self.selected_coins = current_selection
        self.status_label.configure(text=f"{len(self.selected_coins)} / 10 Selected")

    def append_log(self, text):
        """Thread-safe way to append text to the GUI console."""
        # Using the main thread's event loop to safely update UI from background thread
        self.after(0, self._insert_text, text)

    def _insert_text(self, text):
        self.console_textbox.configure(state="normal")
        self.console_textbox.insert("end", text + "\n")
        self.console_textbox.see("end")  # Auto-scroll to bottom
        self.console_textbox.configure(state="disabled")

    def start_monitoring(self):
        if not self.selected_coins:
            messagebox.showerror("Error", "Please select at least 1 coin from the sidebar.")
            return

        # UI Updates
        self.btn_start.configure(state="disabled", text="Monitoring...")
        self.btn_stop.configure(state="normal")
        
        # Disable checkboxes while running
        for cb, _ in self.checkboxes:
            cb.configure(state="disabled")

        self.append_log(f"--- SYSTEM EXECUTING ---\nStarting background process for: {', '.join(self.selected_coins)}")
        
        # Start Backend Engine
        self.sentinel.set_coins(self.selected_coins)
        self.sentinel.set_demo_mode(self.demo_var.get())
        self.sentinel.start()

    def stop_monitoring(self):
        # Stop Backend Engine
        self.sentinel.stop()

        # UI Updates
        self.btn_start.configure(state="normal", text="▶ Start Monitoring")
        self.btn_stop.configure(state="disabled")
        
        # Enable checkboxes
        for cb, _ in self.checkboxes:
            cb.configure(state="normal")

        self.append_log("\n--- SYSTEM STOPPED ---")

if __name__ == "__main__":
    # Ensure High DPI awareness on Windows
    ctk.set_appearance_mode("Dark")
    ctk.set_default_color_theme("blue")
    
    app = CryptoSentinelGUI()
    app.mainloop()
