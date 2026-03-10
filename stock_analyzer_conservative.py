#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
US Stock Uptrend Analyzer - Conservative Version
"""

import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import time
import warnings
warnings.filterwarnings('ignore')

def analyze_stock(ticker, company, start_date, end_date):
    """Analyze a single stock for uptrend pattern"""
    retries = 0
    max_retries = 5
    
    while retries < max_retries:
        try:
            stock = yf.Ticker(ticker)
            hist = stock.history(start=start_date, end=end_date, timeout=30)
            
            if hist is None or len(hist) < 50:
                return None, "Insufficient data"
            
            prices = hist
            highs = prices['High'].values.flatten()
            lows = prices['Low'].values.flatten()
            
            # Find pivot points
            window = 15
            pivot_highs = []
            pivot_lows = []
            
            for i in range(window, len(prices) - window):
                is_high = all(highs[i] >= highs[i-j] for j in range(1, window+1)) and \
                          all(highs[i] >= highs[i+j] for j in range(1, window+1))
                if is_high:
                    pivot_highs.append((i, float(highs[i])))
                
                is_low = all(lows[i] <= lows[i-j] for j in range(1, window+1)) and \
                         all(lows[i] <= lows[i+j] for j in range(1, window+1))
                if is_low:
                    pivot_lows.append((i, float(lows[i])))
            
            if len(pivot_highs) < 3 or len(pivot_lows) < 3:
                return None, f"Not enough pivots"
            
            high_values = [h[1] for h in pivot_highs]
            low_values = [l[1] for l in pivot_lows]
            
            hh_count = sum(1 for i in range(1, len(high_values)) if high_values[i] > high_values[i-1])
            hl_count = sum(1 for i in range(1, len(low_values)) if low_values[i] > low_values[i-1])
            
            hh_ratio = hh_count / max(len(high_values) - 1, 1)
            hl_ratio = hl_count / max(len(low_values) - 1, 1)
            
            start_price = float(prices['Close'].iloc[0])
            end_price = float(prices['Close'].iloc[-1])
            total_return = (end_price - start_price) / start_price * 100
            
            confidence = (hh_ratio * 40 + hl_ratio * 40 + min(max(total_return, 0) / 100 * 20, 20))
            confidence = min(100, confidence)
            
            is_uptrend = (hh_ratio >= 0.6 and hl_ratio >= 0.6 and total_return > 0)
            
            return {
                'Ticker': ticker,
                'Company': company,
                'Current_Price': round(end_price, 2),
                'Return_2Y_Pct': round(total_return, 2),
                'Confidence': round(confidence, 1),
                'Is_Uptrend': is_uptrend,
                'HH_Pct': round(hh_ratio * 100, 1),
                'HL_Pct': round(hl_ratio * 100, 1)
            }, None
            
        except Exception as e:
            error_msg = str(e)
            if "Rate" in error_msg or "Too Many" in error_msg:
                wait_time = 15 + retries * 10
                print(f"      Rate limited, waiting {wait_time}s...")
                time.sleep(wait_time)
                retries += 1
            else:
                return None, error_msg[:40]
    
    return None, "Max retries exceeded"

def main():
    end_date = datetime.now()
    start_date = end_date - timedelta(days=730)
    
    print(f"Analysis Period: {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}")
    print()
    
    # 15 major US stocks
    stocks = [
        ('AAPL', 'Apple'),
        ('MSFT', 'Microsoft'),
        ('GOOGL', 'Alphabet'),
        ('AMZN', 'Amazon'),
        ('NVDA', 'NVIDIA'),
        ('META', 'Meta'),
        ('TSLA', 'Tesla'),
        ('BRK-B', 'Berkshire'),
        ('JPM', 'JPMorgan'),
        ('V', 'Visa'),
        ('JNJ', 'J&J'),
        ('WMT', 'Walmart'),
        ('UNH', 'UnitedHealth'),
        ('MA', 'Mastercard'),
        ('PG', 'P&G')
    ]
    
    results = []
    failed = []
    
    print(f"Analyzing {len(stocks)} major US stocks...")
    print("-" * 60)
    
    for i, (ticker, company) in enumerate(stocks):
        print(f"[{i+1:2}/{len(stocks)}] {ticker:6} - ", end="", flush=True)
        
        result, error = analyze_stock(ticker, company, start_date, end_date)
        
        if result:
            results.append(result)
            status = "PASS" if result['Is_Uptrend'] else "FAIL"
            print(f"{status} | Return: {result['Return_2Y_Pct']:7.2f}% | Conf: {result['Confidence']:5.1f}")
        else:
            print(f"ERROR: {error}")
            failed.append(ticker)
        
        time.sleep(5)  # 5 second delay between stocks
    
    # Results
    df = pd.DataFrame(results)
    
    if len(df) == 0:
        print("\nNo data retrieved")
        return
    
    uptrend = df[df['Is_Uptrend'] == True].sort_values('Confidence', ascending=False)
    
    print("\n" + "=" * 60)
    print("RESULTS SUMMARY")
    print(f"Successful: {len(df)} | Uptrend: {len(uptrend)} | Failed: {len(failed)}")
    print("=" * 60)
    
    df.to_csv('us_stock_analysis_all.csv', index=False)
    print("\nSaved: us_stock_analysis_all.csv")
    
    if len(uptrend) > 0:
        uptrend.to_csv('us_stock_uptrend_results.csv', index=False)
        print("Saved: us_stock_uptrend_results.csv")
        
        print("\n" + "=" * 60)
        print("UPTREND STOCKS (Higher Lows & Higher Highs Pattern)")
        print("=" * 60)
        
        for _, row in uptrend.iterrows():
            print(f"  {row['Ticker']:6} | {row['Company']:12} | ${row['Current_Price']:8.2f} | "
                  f"+{row['Return_2Y_Pct']:6.2f}% | Conf: {row['Confidence']:4.1f}")
    else:
        print("\nNo stocks found in uptrend pattern")
    
    if failed:
        print(f"\nFailed tickers: {', '.join(failed)}")

if __name__ == "__main__":
    main()
