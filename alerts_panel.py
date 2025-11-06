#!/usr/bin/env python3
import yfinance as yf
import time
import os

# Price alerts configuration
PRICE_ALERTS = {
    'AAPL': {'above': 200, 'below': 150},
    'TSLA': {'above': 250, 'below': 180},
    'BTC-USD': {'above': 60000, 'below': 50000},
    'NVDA': {'above': 150, 'below': 100}
}

def clear_screen():
    os.system('clear')

def check_alerts():
    alerts = []
    recommendations = []
    
    for symbol, levels in PRICE_ALERTS.items():
        try:
            ticker = yf.Ticker(symbol)
            hist = ticker.history(period='1d')
            if len(hist) == 0: continue
            
            current = hist['Close'].iloc[-1]
            
            # Check price alerts
            if current >= levels['above']:
                alerts.append(f"🚨 {symbol} ABOVE ${levels['above']} - Now: ${current:.2f}")
            elif current <= levels['below']:
                alerts.append(f"🚨 {symbol} BELOW ${levels['below']} - Now: ${current:.2f}")
            
            # Simple momentum recommendation
            if len(hist) > 5:
                change_5d = ((current - hist['Close'].iloc[-5]) / hist['Close'].iloc[-5]) * 100
                if change_5d > 5:
                    recommendations.append(f"📈 {symbol}: Strong uptrend (+{change_5d:.1f}% 5D)")
                elif change_5d < -5:
                    recommendations.append(f"📉 {symbol}: Downtrend ({change_5d:.1f}% 5D)")
                    
        except: pass
    
    return alerts, recommendations

while True:
    clear_screen()
    print("╔══════════════════════════════════════╗")
    print("║        ALERTS & RECOMMENDATIONS     ║")
    print("╚══════════════════════════════════════╝")
    
    alerts, recommendations = check_alerts()
    
    print("\n🔔 PRICE ALERTS:")
    print("─" * 40)
    if alerts:
        for alert in alerts[:3]:  # Show top 3 alerts
            print(alert)
    else:
        print("No active alerts")
    
    print("\n💡 RECOMMENDATIONS:")
    print("─" * 40)
    if recommendations:
        for rec in recommendations[:4]:  # Show top 4 recommendations
            print(rec)
    else:
        print("No strong signals detected")
    
    print("\n⚙️ MONITORING:")
    print("─" * 40)
    for symbol in PRICE_ALERTS.keys():
        print(f"• {symbol}: Above ${PRICE_ALERTS[symbol]['above']} / Below ${PRICE_ALERTS[symbol]['below']}")
    
    print(f"\nLast check: {time.strftime('%H:%M:%S')}")
    time.sleep(60)