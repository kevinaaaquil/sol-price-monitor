# SOL Price Monitor

A real-time Solana (SOL) price monitoring tool that alerts you when the price crosses your target thresholds. Built with Python, it connects to Binance WebSocket API to provide live price updates with visual indicators and audio alerts.

## Features

- 🔴 **Real-time Price Monitoring**: Live SOL/USDT price updates via Binance WebSocket
- 🎯 **Multiple Target Prices**: Set multiple price targets and get alerts when any are crossed
- 🔊 **Audio Alerts**: Plays a sound notification when price crosses your targets
- 🎨 **Color-coded Display**: Visual indicators show price movement (green ▲ for up, red ▼ for down)
- 📊 **Distance Tracking**: Shows how far the current price is from each target as a percentage
- 🔔 **Bidirectional Alerts**: Alerts trigger when price crosses targets in either direction (above or below)

## Requirements

- Python 3.9 or higher
- Internet connection (for Binance API access)

## Installation

1. Clone this repository:
```bash
git clone https://github.com/yourusername/sol-price-monitor.git
cd sol-price-monitor
```

2. Create a virtual environment (recommended):
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

1. Run the script:
```bash
python main.py
```

2. The script will:
   - Fetch the current SOL price from Binance
   - Prompt you to enter target prices (one at a time)
   - Press Enter with an empty input when you're done entering targets

3. The monitor will:
   - Display real-time price updates with color-coded movement indicators
   - Show the distance to each target as a percentage
   - Play an audio alert and print a notification when any target is crossed
   - Continue monitoring until you stop it (Ctrl+C)

## Example

```
Current SOL price: $150.25

Enter your target prices (press Enter with empty input to finish):

Enter target price #1 in USD (or press Enter to finish): $155
Target is 3.2% above current price

Enter target price #2 in USD (or press Enter to finish): $145
Target is 3.5% below current price

Enter target price #3 in USD (or press Enter to finish): 

Connected to Binance WebSocket stream
Monitoring SOL price... Targets: $145.00, $155.00
Will alert on EVERY crossing of ANY target price!

$150.30 ▲ | Targets: $145.00 (3.5%) | $155.00 (3.1%)
$150.45 ▲ | Targets: $145.00 (3.6%) | $155.00 (3.0%)
...
Price crossed target(s)!
Current price $155.10 is above target $155.00 by 0.1%
[Alert sound plays]
```

## Notes

- The monitor alerts on **every crossing** of a target price, meaning if price crosses above and then back below (or vice versa), you'll get alerts for both crossings
- Price updates are displayed in real-time with color coding and movement indicators
- The script runs until manually stopped with Ctrl+C
- Requires an active internet connection to access Binance APIs

## Disclaimer

This tool is for informational purposes only. Cryptocurrency trading involves risk, and you should do your own research before making any trading decisions.

## P.S.

I used AI to write this README, not this code.