#!/usr/bin/env python3
import yfinance as yf
import time
import os
from datetime import datetime

WATCHLIST = ['AAPL', 'TSLA', 'NVDA', 'AMZN', 'MSFT', 'GOOGL', 'META', 'BTC-USD', 'ETH-USD', 'SPY', 'QQQ']

def clear_screen():
    os.system('clear')

def format_volume(volume):
    """Format volume to human readable format"""
    if volume >= 1_000_000_000:
        return f"{volume/1_000_000_000:.1f}B"
    elif volume >= 1_000_000:
        return f"{volume/1_000_000:.1f}M"
    elif volume >= 1_000:
        return f"{volume/1_000:.1f}K"
    return str(int(volume))

def format_currency(value):
    """Format currency values"""
    if value >= 1_000_000_000_000:
        return f"${value/1_000_000_000_000:.1f}T"
    elif value >= 1_000_000_000:
        return f"${value/1_000_000_000:.1f}B"
    elif value >= 1_000_000:
        return f"${value/1_000_000:.1f}M"
    return f"${value:.0f}"

def get_stock_data(symbol):
    try:
        ticker = yf.Ticker(symbol)
        info = ticker.info
        hist = ticker.history(period='2d')
        
        if len(hist) < 2:
            return None
        
        current = hist['Close'].iloc[-1]
        prev_close = hist['Close'].iloc[-2]
        change = current - prev_close
        change_pct = (change / prev_close) * 100
        
        # Get day range from today's data
        today_data = ticker.history(period='1d', interval='1m')
        if len(today_data) > 0:
            day_high = today_data['High'].max()
            day_low = today_data['Low'].min()
            day_range_pct = ((day_high - day_low) / prev_close) * 100
        else:
            day_high = current
            day_low = current
            day_range_pct = 0
        
        # Get additional metrics
        volume = hist['Volume'].iloc[-1] if 'Volume' in hist else 0
        market_cap = info.get('marketCap', 0)
        pe_ratio = info.get('trailingPE', 'N/A')
        fifty_two_high = info.get('fiftyTwoWeekHigh', current)
        fifty_two_low = info.get('fiftyTwoWeekLow', current)
        
        # Calculate 52-week position
        if fifty_two_high != fifty_two_low:
            fifty_two_position = ((current - fifty_two_low) / (fifty_two_high - fifty_two_low)) * 100
        else:
            fifty_two_position = 50
        
        return {
            'symbol': symbol,
            'name': info.get('shortName', symbol),
            'price': current,
            'change': change,
            'change_pct': change_pct,
            'prev_close': prev_close,
            'day_high': day_high,
            'day_low': day_low,
            'day_range_pct': day_range_pct,
            'volume': volume,
            'market_cap': market_cap,
            'pe_ratio': pe_ratio,
            'fifty_two_high': fifty_two_high,
            'fifty_two_low': fifty_two_low,
            'fifty_two_position': fifty_two_position
        }
    except Exception as e:
        return None

def get_market_status():
    """Check if market is open"""
    now = datetime.now()
    hour = now.hour
    weekday = now.weekday()
    
    # US Market hours: 9:30 AM - 4:00 PM ET (approx 13:30-20:00 UTC)
    if weekday < 5:  # Monday-Friday
        if 13 <= hour < 20:  # Market open
            return "🟢 MARKET OPEN"
        elif hour < 13:  # Pre-market
            return "🟡 PRE-MARKET"
        else:  # After-hours
            return "🔴 AFTER-HOURS"
    else:  # Weekend
        return "⚪ WEEKEND"

def display_progress_bar(percentage, width=20):
    """Display a progress bar for 52-week range"""
    filled = int(width * percentage / 100)
    bar = "█" * filled + "░" * (width - filled)
    return f"[{bar}] {percentage:.1f}%"

while True:
    clear_screen()
    
    # Header with market status
    market_status = get_market_status()
    print("╔══════════════════════════════════════════════════════════════════════════════╗")
    print(f"║                     LIVE STOCKS & CRYPTO - {market_status:<15}           ║")
    print("╚══════════════════════════════════════════════════════════════════════════════╝")
    
    # Column headers
    print(f"{'Symbol':<8} {'Price':<10} {'Change':<10} {'Day Range':<15} {'Volume':<12} {'52W Pos':<10}")
    print("─" * 85)
    
    total_change = 0
    valid_symbols = 0
    
    for symbol in WATCHLIST:
        data = get_stock_data(symbol)
        if data:
            valid_symbols += 1
            total_change += data['change_pct']
            
            # Colors and icons
            icon = "🟢" if data['change'] >= 0 else "🔴"
            change_sign = "+" if data['change'] >= 0 else ""
            
            # Format day range
            day_range_str = f"${data['day_low']:.1f}-${data['day_high']:.1f}"
            
            # Format 52-week position as progress bar
            position_bar = display_progress_bar(data['fifty_two_position'], width=8)
            
            print(f"{icon} {data['symbol']:<6} ${data['price']:<8.2f} {change_sign}{data['change_pct']:<8.2f}% {day_range_str:<15} {format_volume(data['volume']):<11} {position_bar}")
    
    # Footer with summary
    print("─" * 85)
    if valid_symbols > 0:
        avg_change = total_change / valid_symbols
        avg_icon = "🟢" if avg_change >= 0 else "🔴"
        avg_sign = "+" if avg_change >= 0 else ""
        print(f"{avg_icon} Portfolio Avg: {avg_sign}{avg_change:.2f}% | {valid_symbols} symbols | {datetime.now().strftime('%H:%M:%S')}")
    else:
        print(f"❌ No data available | {datetime.now().strftime('%H:%M:%S')}")
    
    print("─" * 85)
    print("💡 Navigate: Ctrl+B + Arrow Keys | Detach: Ctrl+B + D | Stop: tmux kill-session -t stock-dash")
    
    time.sleep(30)  # Update every 30 seconds