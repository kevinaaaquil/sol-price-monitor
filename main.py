import json
import websocket
import threading
import rel
import requests
import beepy
import os
from time import sleep

# ANSI color codes
GREEN = '\033[32m'
RED = '\033[31m'
RESET = '\033[0m'
BOLD = '\033[1m'

class PriceTarget:
    def __init__(self, price):
        self.price = price
        self.is_above = None  # Will be set based on initial price
    
    def has_crossed(self, current_price, last_above):
        """Check if price has crossed this target"""
        current_above = current_price > self.price
        crossed = current_above != last_above
        self.is_above = current_above
        return crossed

class SOLPriceMonitor:
    def __init__(self):
        self.current_price = self.get_initial_price()
        self.targets = self.get_target_prices()
        self.ws = None
        self.last_price = self.current_price
        
        # Initialize target states
        for target in self.targets:
            target.is_above = self.current_price > target.price
    
    def get_initial_price(self):
        """Get current SOL price from Binance REST API"""
        try:
            url = "https://api.binance.com/api/v3/ticker/price"
            params = {"symbol": "SOLUSDC"}
            response = requests.get(url, params=params)
            data = response.json()
            price = float(data["price"])
            print(f"\nCurrent SOL price: ${price:.2f}")
            return price
        except Exception as e:
            print(f"Error fetching initial price: {e}")
            return None
    
    def get_target_prices(self):
        """Prompt user for multiple target prices"""
        targets = []
        print("\nEnter your target prices (press Enter with empty input to finish):")
        
        while True:
            try:
                price_input = input(f"\nEnter target price #{len(targets) + 1} in USD (or press Enter to finish): $")
                
                if not price_input:
                    if not targets:
                        print("Please enter at least one target price")
                        continue
                    break
                
                price = float(price_input)
                if price <= 0:
                    print("Please enter a positive number")
                    continue
                
                # Show how far away the target is from current price
                if self.current_price:
                    diff_percent = ((price - self.current_price) / self.current_price) * 100
                    print(f"Target is {abs(diff_percent):.1f}% {'above' if diff_percent > 0 else 'below'} current price")
                
                targets.append(PriceTarget(price))
                
            except ValueError:
                print("Please enter a valid number")
        
        # Sort targets by price
        targets.sort(key=lambda x: x.price)
        return targets
    
    def get_price_color(self, price):
        """Determine color based on price movement"""
        return GREEN if price > self.last_price else RED if price < self.last_price else RESET
    
    def format_price_display(self, price):
        """Format price with color and movement indicator"""
        color = self.get_price_color(price)
        movement = '▲' if price > self.last_price else '▼' if price < self.last_price else '■'
        
        # Format all targets and their distances
        target_info = []
        for target in self.targets:
            distance = abs(target.price - price)
            distance_percent = (distance / price) * 100
            target_info.append(f"${target.price:.2f} ({distance_percent:.1f}%)")
        
        targets_str = " | ".join(target_info)
        
        return (f"{color}{BOLD}${price:.2f} {movement}{RESET} | "
                f"Targets: {targets_str}")
    
    def check_target_crossings(self, current_price):
        """Check if price has crossed any targets"""
        crossed_targets = []
        for target in self.targets:
            last_above = target.is_above
            if target.has_crossed(current_price, last_above):
                crossed_targets.append(target)
        return crossed_targets
    
    def play_alert(self):
        """Play alert sound using beepy"""
        try:
            threading.Thread(target=self._play_sound).start()
        except Exception as e:
            print(f"\nError playing sound: {e}")
    
    def _play_sound(self):
        """Internal method to play sound in thread"""
        try:
            beepy.beep(sound="alert")
            sleep(0.1)
        except Exception as e:
            print(f"\nError playing sound: {e}")
    
    def on_message(self, ws, message):
        """Handle incoming WebSocket messages"""
        try:
            data = json.loads(message)
            self.current_price = float(data['p'])
            
            # Check for target price crossings
            crossed_targets = self.check_target_crossings(self.current_price)
            if crossed_targets:
                self.trigger_alert(crossed_targets)
            
            # Format and display price with color
            display_text = self.format_price_display(self.current_price)
            print(f"\r{display_text}", end="")
            
            self.last_price = self.current_price
                    
        except Exception as e:
            print(f"\nError processing message: {e}")
    
    def trigger_alert(self, crossed_targets):
        """Handle alert triggering for crossed targets"""
        print(f"\n{BOLD}Price crossed target(s)!{RESET}")
        for target in crossed_targets:
            direction = "above" if self.current_price > target.price else "below"
            diff_percent = abs((self.current_price - target.price) / target.price * 100)
            print(f"Current price ${self.current_price:.2f} is {direction} target ${target.price:.2f} by {diff_percent:.1f}%")
        self.play_alert()

    def on_error(self, ws, error):
        """Handle WebSocket errors"""
        print(f"\nWebSocket Error: {error}")

    def on_close(self, ws, close_status_code, close_msg):
        """Handle WebSocket connection closing"""
        print("\nWebSocket Connection Closed")

    def on_open(self, ws):
        """Handle WebSocket connection opening"""
        print("\nConnected to Binance WebSocket stream")
        target_prices = ", ".join([f"${t.price:.2f}" for t in self.targets])
        print(f"Monitoring SOL price... Targets: {target_prices}")
        print("Will alert on EVERY crossing of ANY target price!")
        # Subscribe to SOL/USDT trade stream
        subscribe_message = {
            "method": "SUBSCRIBE",
            "params": [
                "solusdt@trade"
            ],
            "id": 1
        }
        ws.send(json.dumps(subscribe_message))

    def start_monitoring(self):
        """Start the WebSocket connection and monitoring"""
        websocket.enableTrace(False)
        self.ws = websocket.WebSocketApp(
            "wss://stream.binance.com:9443/ws",
            on_message=self.on_message,
            on_error=self.on_error,
            on_close=self.on_close,
            on_open=self.on_open
        )
        
        self.ws.run_forever(dispatcher=rel)
        rel.signal(2, rel.abort)
        rel.dispatch()

if __name__ == "__main__":
    try:
        monitor = SOLPriceMonitor()
        monitor.start_monitoring()
    except KeyboardInterrupt:
        print("\nStopping price monitor...")