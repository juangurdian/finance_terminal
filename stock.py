#!/usr/bin/env python3
import yfinance as yf
import time
import os
from datetime import datetime
import math

# Professional stock watchlist - categorized
STOCK_WATCHLIST = {
    'Tech Giants': ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'META', 'NVDA'],
    'Semiconductors': ['AMD', 'INTC', 'QCOM', 'AVGO', 'TSM', 'ASML'],
    'Consumer & Retail': ['TSLA', 'NFLX', 'DIS', 'COST', 'MCD', 'SBUX'],
    'Finance & ETFs': ['JPM', 'V', 'MA', 'SPY', 'QQQ', 'DIA']
}

# Sector colors for visual organization
SECTOR_COLORS = {
    'Tech Giants': '🔵',
    'Semiconductors': '🟣', 
    'Consumer & Retail': '🟢',
    'Finance & ETFs': '🟡'
}

# Market hours check
def is_market_open():
    """Check if US market is open"""
    now = datetime.now()
    hour = now.hour
    minute = now.minute
    weekday = now.weekday()
    
    # US Market hours: 9:30 AM - 4:00 PM ET (13:30-20:00 UTC)
    if weekday < 5:  # Monday-Friday
        if (13 <= hour < 20) or (hour == 13 and minute >= 30) or (hour == 20 and minute == 0):
            return "🟢 MARKET OPEN"
        elif hour < 13:
            return "🟡 PRE-MARKET"
        else:
            return "🔴 AFTER-HOURS"
    else:
        return "⚪ WEEKEND"

def clear_screen():
    os.system('clear')

def format_volume(volume):
    """Format volume for stocks"""
    if volume >= 1_000_000_000:
        return f"{volume/1_000_000_000:.1f}B"
    elif volume >= 1_000_000:
        return f"{volume/1_000_000:.1f}M"
    elif volume >= 1_000:
        return f"{volume/1_000:.1f}K"
    return f"{volume:.0f}"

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
    """Get comprehensive stock data"""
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
        
        # Get intraday data for day range
        today_data = ticker.history(period='1d', interval='1h')
        if len(today_data) > 0:
            day_high = today_data['High'].max()
            day_low = today_data['Low'].min()
            day_range_pct = ((day_high - day_low) / prev_close) * 100
        else:
            day_high = current
            day_low = current
            day_range_pct = 0
        
        # Comprehensive financial metrics
        volume = hist['Volume'].iloc[-1] if 'Volume' in hist else 0
        market_cap = info.get('marketCap', 0)
        pe_ratio = info.get('trailingPE', 'N/A')
        forward_pe = info.get('forwardPE', 'N/A')
        peg_ratio = info.get('pegRatio', 'N/A')
        
        # 52-week metrics
        fifty_two_high = info.get('fiftyTwoWeekHigh', current)
        fifty_two_low = info.get('fiftyTwoWeekLow', current)
        
        # Calculate position in 52-week range
        if fifty_two_high != fifty_two_low:
            fifty_two_position = ((current - fifty_two_low) / (fifty_two_high - fifty_two_low)) * 100
        else:
            fifty_two_position = 50
        
        # Additional metrics
        beta = info.get('beta', 'N/A')
        dividend_yield = info.get('dividendYield', 0)
        if dividend_yield:
            dividend_yield = dividend_yield * 100
        
        # Volume vs average
        avg_volume = info.get('averageVolume', volume)
        if avg_volume > 0:
            volume_ratio = volume / avg_volume
        else:
            volume_ratio = 1
        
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
            'avg_volume': avg_volume,
            'volume_ratio': volume_ratio,
            'market_cap': market_cap,
            'pe_ratio': pe_ratio,
            'forward_pe': forward_pe,
            'peg_ratio': peg_ratio,
            'fifty_two_high': fifty_two_high,
            'fifty_two_low': fifty_two_low,
            'fifty_two_position': fifty_two_position,
            'beta': beta,
            'dividend_yield': dividend_yield,
            'sector': info.get('sector', 'N/A'),
            'industry': info.get('industry', 'N/A')
        }
    except Exception as e:
        return None

def create_progress_bar(percentage, width=12):
    """Create a visual progress bar"""
    filled = min(width, max(0, int(width * percentage / 100)))
    bar = "█" * filled + "░" * (width - filled)
    return f"{bar} {percentage:.1f}%"

def get_market_summary():
    """Get overall market performance"""
    try:
        # Use SPY as market proxy
        spy = yf.Ticker("SPY")
        hist = spy.history(period='2d')
        if len(hist) >= 2:
            current = hist['Close'].iloc[-1]
            prev = hist['Close'].iloc[-2]
            change_pct = ((current - prev) / prev) * 100
            return change_pct
    except:
        pass
    return 0

def display_stock_dashboard():
    clear_screen()
    
    market_status = is_market_open()
    market_performance = get_market_summary()
    
    # Header with market overview
    print("╔══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════╗")
    print(f"║                                   📊 PROFESSIONAL STOCK DASHBOARD - {market_status:<20} 📊                                  ║")
    print("╚══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════╝")
    
    # Market summary
    market_icon = "🟢" if market_performance >= 0 else "🔴"
    print(f"{market_icon} S&P 500 (SPY): {market_performance:+.2f}% | {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("─" * 140)
    
    all_stock_data = []
    
    # Display stocks by category
    for category, symbols in STOCK_WATCHLIST.items():
        sector_icon = SECTOR_COLORS.get(category, '⚪')
        print(f"\n{sector_icon} {category.upper()}")
        print(f"{'Symbol':<8} {'Price':<10} {'Change':<10} {'Volume':<12} {'P/E':<8} {'52W Pos':<15} {'Day Range':<18} {'Beta':<6}")
        print("─" * 100)
        
        for symbol in symbols:
            data = get_stock_data(symbol)
            if data:
                all_stock_data.append(data)
                
                # Color coding
                change_icon = "🟢" if data['change'] >= 0 else "🔴"
                change_sign = "+" if data['change'] >= 0 else ""
                
                # Format P/E ratio
                pe_display = f"{data['pe_ratio']:.1f}" if isinstance(data['pe_ratio'], (int, float)) else str(data['pe_ratio'])
                
                # Volume indicator
                volume_indicator = ""
                if isinstance(data['volume_ratio'], (int, float)):
                    if data['volume_ratio'] > 1.5:
                        volume_indicator = "🔥"
                    elif data['volume_ratio'] > 2.0:
                        volume_indicator = "🚀"
                
                # 52-week position bar
                position_bar = create_progress_bar(data['fifty_two_position'])
                
                # Day range
                day_range = f"${data['day_low']:.1f}-${data['day_high']:.1f}"
                
                # Beta indicator
                beta_display = f"{data['beta']:.1f}" if isinstance(data['beta'], (int, float)) else str(data['beta'])
                
                print(f"{change_icon} {data['symbol']:<6} ${data['price']:<8.2f} {change_sign}{data['change_pct']:<8.2f}% "
                      f"{format_volume(data['volume']):<10}{volume_indicator} {pe_display:<7} {position_bar:<14} "
                      f"{day_range:<17} {beta_display:<5}")
            else:
                print(f"❌ {symbol:<6} {'N/A':<8} {'N/A':<8} {'N/A':<10} {'N/A':<7} {'N/A':<14} {'N/A':<17} {'N/A':<5}")
    
    # Summary statistics
    print("\n" + "─" * 140)
    if all_stock_data:
        total_change = sum(data['change_pct'] for data in all_stock_data)
        avg_change = total_change / len(all_stock_data)
        avg_icon = "🟢" if avg_change >= 0 else "🔴"
        avg_sign = "+" if avg_change >= 0 else ""
        
        # Find top gainer and loser
        gainers = sorted(all_stock_data, key=lambda x: x['change_pct'], reverse=True)
        losers = sorted(all_stock_data, key=lambda x: x['change_pct'])
        
        print(f"{avg_icon} PORTFOLIO SUMMARY: Avg Change {avg_sign}{avg_change:.2f}% | "
              f"Top Gainer: {gainers[0]['symbol']} ({gainers[0]['change_pct']:+.2f}%) | "
              f"Top Loser: {losers[0]['symbol']} ({losers[0]['change_pct']:+.2f}%)")
    
    print("─" * 140)
    print("📈 Professional Metrics: P/E Ratio | 52-Week Position | Volume vs Average | Beta | Day Range")
    print("🔄 Auto-refresh every 45s | Press Ctrl+C to exit")

def main():
    while True:
        try:
            display_stock_dashboard()
            time.sleep(45)  # Update every 45 seconds
        except KeyboardInterrupt:
            print("\n👋 Professional stock dashboard stopped. Happy trading! 📈")
            break
        except Exception as e:
            print(f"Error: {e}")
            time.sleep(60)

if __name__ == "__main__":
    main()