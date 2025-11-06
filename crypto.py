#!/usr/bin/env python3
import yfinance as yf
import requests
import time
import os
from datetime import datetime

# Major cryptocurrencies to track
CRYPTO_SYMBOLS = [
    'BTC-USD', 'ETH-USD', 'SOL-USD', 'BNB-USD',
    'XRP-USD', 'ADA-USD', 'AVAX-USD', 'DOT-USD',
    'DOGE-USD', 'MATIC-USD', 'LTC-USD', 'LINK-USD'
]

# Crypto emoji mapping
CRYPTO_EMOJIS = {
    'BTC-USD': '₿', 'ETH-USD': '🔷', 'SOL-USD': '⚡', 'BNB-USD': '🟡',
    'XRP-USD': '❌', 'ADA-USD': 'Α', 'AVAX-USD': '❄️', 'DOT-USD': '●',
    'DOGE-USD': '🐕'
}

def clear_screen():
    os.system('clear')

def get_crypto_color(change_percent):
    """Get color based on crypto performance"""
    if change_percent > 5:
        return "🟢"  # Strong green for big gains
    elif change_percent > 0:
        return "🟡"  # Yellow for small gains
    elif change_percent > -5:
        return "🔴"  # Red for small losses
    else:
        return "💀"  # Skull for big losses

def format_crypto_price(price):
    """Format crypto prices appropriately"""
    if price >= 1000:
        return f"${price:,.0f}"
    elif price >= 1:
        return f"${price:,.2f}"
    else:
        return f"${price:.4f}"

def format_volume(volume):
    """Format volume for crypto"""
    if volume >= 1_000_000_000:
        return f"{volume/1_000_000_000:.1f}B"
    elif volume >= 1_000_000:
        return f"{volume/1_000_000:.1f}M"
    elif volume >= 1_000:
        return f"{volume/1_000:.1f}K"
    return f"{volume:.0f}"

def get_crypto_data(symbol):
    """Get comprehensive crypto data"""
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
        
        # Get 24h high/low
        day_hist = ticker.history(period='1d', interval='1h')
        if len(day_hist) > 0:
            day_high = day_hist['High'].max()
            day_low = day_hist['Low'].min()
            day_range_pct = ((day_high - day_low) / prev_close) * 100
        else:
            day_high = current
            day_low = current
            day_range_pct = 0
        
        # Crypto-specific metrics
        market_cap = info.get('marketCap', 0)
        volume_24h = info.get('volume24Hr', info.get('volume', 0))
        circulating_supply = info.get('circulatingSupply', 0)
        
        return {
            'symbol': symbol,
            'name': info.get('shortName', symbol.replace('-USD', '')),
            'price': current,
            'change': change,
            'change_pct': change_pct,
            'day_high': day_high,
            'day_low': day_low,
            'day_range_pct': day_range_pct,
            'volume_24h': volume_24h,
            'market_cap': market_cap,
            'circulating_supply': circulating_supply,
            'emoji': CRYPTO_EMOJIS.get(symbol, '🪙')
        }
    except Exception as e:
        return None

def get_crypto_fear_greed():
    """Get Crypto Fear & Greed Index (mock data - you can replace with real API)"""
    try:
        # This is mock data - you can replace with actual API call
        # Real API: https://api.alternative.me/fng/
        fear_greed_levels = ["Extreme Fear", "Fear", "Neutral", "Greed", "Extreme Greed"]
        import random
        index = random.randint(0, 100)
        level = fear_greed_levels[index // 25]
        
        if index <= 25:
            emoji = "😱"
        elif index <= 45:
            emoji = "😨"
        elif index <= 55:
            emoji = "😐"
        elif index <= 75:
            emoji = "😊"
        else:
            emoji = "🚀"
            
        return index, level, emoji
    except:
        return 50, "Neutral", "😐"

def get_bitcoin_dominance():
    """Get Bitcoin dominance (mock data)"""
    try:
        # Mock data - replace with real API if desired
        import random
        dominance = 40 + random.random() * 20  # Between 40-60%
        return dominance
    except:
        return 50.0

def create_progress_bar(percentage, width=15):
    """Create a visual progress bar"""
    filled = int(width * percentage / 100)
    bar = "█" * filled + "░" * (width - filled)
    return bar

def display_crypto_dashboard():
    clear_screen()
    
    # Get market sentiment data
    fear_greed_index, fear_greed_level, fear_greed_emoji = get_crypto_fear_greed()
    btc_dominance = get_bitcoin_dominance()
    
    # Header with market sentiment
    print("╔══════════════════════════════════════════════════════════════════════════════╗")
    print("║                            🚀 CRYPTO DASHBOARD 🚀                          ║")
    print("╚══════════════════════════════════════════════════════════════════════════════╝")
    
    # Market overview
    print(f"📊 Market Sentiment: {fear_greed_emoji} {fear_greed_index}/100 ({fear_greed_level})")
    print(f"₿ Bitcoin Dominance: {btc_dominance:.1f}%")
    print("─" * 85)
    
    # Crypto data table
    print(f"{'':<2} {'Crypto':<8} {'Price':<12} {'24h Change':<12} {'24h Range':<18} {'Volume':<12} {'Market Cap':<12}")
    print("─" * 85)
    
    total_market_cap = 0
    valid_cryptos = 0
    
    for symbol in CRYPTO_SYMBOLS:
        data = get_crypto_data(symbol)
        if data:
            valid_cryptos += 1
            total_market_cap += data['market_cap']
            
            emoji = data['emoji']
            color_icon = get_crypto_color(data['change_pct'])
            change_sign = "+" if data['change_pct'] >= 0 else ""
            
            # Format 24h range
            range_str = f"${data['day_low']:.1f}-${data['day_high']:.1f}"
            if data['price'] < 1:
                range_str = f"${data['day_low']:.4f}-${data['day_high']:.4f}"
            
            print(f"{color_icon}{emoji} {data['symbol'].replace('-USD', ''):<6} {format_crypto_price(data['price']):<11} "
                  f"{change_sign}{data['change_pct']:<10.1f}% {range_str:<17} "
                  f"{format_volume(data['volume_24h']):<11} {format_volume(data['market_cap']):<11}")
    
    # Footer with totals
    print("─" * 85)
    
    # Calculate total market performance (simplified)
    if valid_cryptos > 0:
        avg_market_cap = total_market_cap / valid_cryptos
        print(f"📈 Tracking {valid_cryptos} cryptocurrencies | Total Market Cap: ${total_market_cap/1e12:.1f}T")
    else:
        print("❌ No crypto data available")
    
    print(f"⏰ Last update: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} UTC")
    print("─" * 85)
    print("💎 HODL strong! | 🔄 Auto-refresh every 30s | Press Ctrl+C to exit")

def main():
    while True:
        try:
            display_crypto_dashboard()
            time.sleep(30)  # Update every 30 seconds
        except KeyboardInterrupt:
            print("\n👋 Crypto dashboard stopped. To the moon! 🚀")
            break
        except Exception as e:
            print(f"Error: {e}")
            time.sleep(30)

if __name__ == "__main__":
    main()