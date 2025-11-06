#!/usr/bin/env python3
import requests
import time
import os
from datetime import datetime
import textwrap

# Get your free API key from https://www.alphavantage.co/support/#api-key
ALPHA_VANTAGE_API_KEY = "8YGTM7H408ZO7HDG"  # <- Replace with your actual key

def clear_screen():
    os.system('clear')

def fetch_top_market_news():
    """Fetch top market news from Alpha Vantage API"""
    try:
        url = f"https://www.alphavantage.co/query?function=NEWS_SENTIMENT&topics=financial_markets&apikey={ALPHA_VANTAGE_API_KEY}&limit=10"
        response = requests.get(url, timeout=15)
        data = response.json()
        
        news_items = []
        if 'feed' in data:
            for item in data['feed'][:6]:  # Get top 6 news items
                title = item.get('title', 'No title')
                summary = item.get('summary', 'No summary available')
                source = item.get('source', 'Unknown source')
                url = item.get('url', '#')
                time_published = item.get('time_published', '')
                
                # Format the date if available
                if time_published:
                    try:
                        dt = datetime.strptime(time_published, '%Y%m%dT%H%M%S')
                        time_published = dt.strftime('%m/%d %H:%M UTC')
                    except:
                        pass
                
                news_items.append({
                    'title': title,
                    'summary': summary,
                    'source': source,
                    'url': url,
                    'time_published': time_published
                })
            return news_items
        else:
            return get_fallback_news()
    except Exception as e:
        print(f"API Error: {e}")
        return get_fallback_news()

def get_fallback_news():
    """Provide fallback news if API fails"""
    return [{
        'title': 'Enable Live News: Get free API key from Alpha Vantage',
        'summary': 'Visit: https://www.alphavantage.co/support/#api-key',
        'source': 'System',
        'time_published': 'Now'
    }]

def display_news_dashboard():
    clear_screen()
    
    # Header
    print("╔══════════════════════════════════════════════════════════════════════════════╗")
    print("║                          LIVE FINANCIAL NEWS                               ║")
    print("╚══════════════════════════════════════════════════════════════════════════════╝")
    print()
    
    # Fetch news
    news_items = fetch_top_market_news()
    
    # Display news
    for i, item in enumerate(news_items, 1):
        print(f"📰 {item['title']}")
        print(f"   Source: {item['source']} | 🕒 {item['time_published']}")
        print(f"   ──")
        
        # Wrap and display summary
        summary_lines = textwrap.wrap(item['summary'], width=85)
        for line in summary_lines:
            print(f"   {line}")
        
        if i < len(news_items):
            print()
            print("   " + "─" * 70)
            print()

    # Footer
    print("─" * 90)
    print(f"🔄 Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | Auto-refresh every 5 minutes")
    print("💡 Tips: Keep your API key secure | Monitor API usage limits")
    print("─" * 90)

def main():
    while True:
        try:
            display_news_dashboard()
            time.sleep(300)  # Refresh every 5 minutes to respect API limits
        except KeyboardInterrupt:
            print("\n👋 News dashboard stopped. Stay informed!")
            break
        except Exception as e:
            print(f"Unexpected error: {e}")
            time.sleep(300)

if __name__ == "__main__":
    main()