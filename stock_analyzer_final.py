#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
US Stock Uptrend Analyzer - Final Version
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
    try:
        stock = yf.Ticker(ticker)
        hist = stock.history(start=start_date, end=end_date)
        
        if hist is None or len(hist) < 50:
            return None, "Insufficient data"
        
        prices = hist
        highs = prices['High'].values.flatten()
        lows = prices['Low'].values.flatten()
        
        # Find pivot points (local highs and lows)
        window = 15
        pivot_highs = []
        pivot_lows = []
        
        for i in range(window, len(prices) - window):
            # Local high
            if all(highs[i] >= highs[i-j] for j in range(1, window+1)) and \
               all(highs[i] >= highs[i+j] for j in range(1, window+1)):
                pivot_highs.append((i, float(highs[i])))
            
            # Local low
            if all(lows[i] <= lows[i-j] for j in range(1, window+1)) and \
               all(lows[i] <= lows[i+j] for j in range(1, window+1)):
                pivot_lows.append((i, float(lows[i])))
        
        if len(pivot_highs) < 3 or len(pivot_lows) < 3:
            return None, f"Not enough pivots (H:{len(pivot_highs)}, L:{len(pivot_lows)})"
        
        high_values = [h[1] for h in pivot_highs]
        low_values = [l[1] for l in pivot_lows]
        
        # Calculate Higher Highs and Higher Lows ratios
        hh_count = sum(1 for i in range(1, len(high_values)) if high_values[i] > high_values[i-1])
        hl_count = sum(1 for i in range(1, len(low_values)) if low_values[i] > low_values[i-1])
        
        hh_ratio = hh_count / max(len(high_values) - 1, 1)
        hl_ratio = hl_count / max(len(low_values) - 1, 1)
        
        # Calculate returns
        start_price = float(prices['Close'].iloc[0])
        end_price = float(prices['Close'].iloc[-1])
        total_return = (end_price - start_price) / start_price * 100
        
        # Confidence score (0-100)
        confidence = (hh_ratio * 40 + hl_ratio * 40 + min(max(total_return, 0) / 100 * 20, 20))
        confidence = min(100, confidence)
        
        # Uptrend criteria: HH >= 60%, HL >= 60%, positive return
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
        return None, str(e)

def main():
    end_date = datetime.now()
    start_date = end_date - timedelta(days=730)
    
    print(f"Analysis Period: {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}")
    print()
    
    # Top 20 US stocks by market cap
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
        ('PG', 'P&G'),
        ('HD', 'Home Depot'),
        ('CVX', 'Chevron'),
        ('MRK', 'Merck'),
        ('KO', 'Coca-Cola'),
        ('PEP', 'PepsiCo')
    ]
    
    results = []
    failed = []
    
    print(f"Analyzing {len(stocks)} stocks...")
    print("-" * 65)
    
    for i, (ticker, company) in enumerate(stocks):
        print(f"[{i+1:2}/{len(stocks)}] {ticker:6} - ", end="", flush=True)
        
        result, error = analyze_stock(ticker, company, start_date, end_date)
        
        if result:
            results.append(result)
            status = "PASS" if result['Is_Uptrend'] else "FAIL"
            print(f"{status:4} | Return: {result['Return_2Y_Pct']:7.2f}% | Conf: {result['Confidence']:5.1f}")
        else:
            print(f"ERROR: {error[:30]}")
            failed.append(ticker)
        
        time.sleep(2)  # Wait to avoid rate limiting
    
    # Process results
    df = pd.DataFrame(results)
    
    if len(df) == 0:
        print("\nNo data retrieved successfully")
        return
    
    uptrend = df[df['Is_Uptrend'] == True].sort_values('Confidence', ascending=False)
    
    print("\n" + "=" * 65)
    print("ANALYSIS COMPLETE")
    print(f"Successful: {len(df)} | Uptrend: {len(uptrend)} | Failed: {len(failed)}")
    print("=" * 65)
    
    # Save results
    df.to_csv('us_stock_analysis_all.csv', index=False)
    print("\nSaved: us_stock_analysis_all.csv")
    
    if len(uptrend) > 0:
        uptrend.to_csv('us_stock_uptrend_results.csv', index=False)
        print("Saved: us_stock_uptrend_results.csv")
        
        print("\n" + "=" * 65)
        print("STOCKS IN UPTREND (Higher Lows & Higher Highs)")
        print("=" * 65)
        
        for _, row in uptrend.iterrows():
            print(f"  {row['Ticker']:6} | {row['Company']:12} | ${row['Current_Price']:8.2f} | "
                  f"Return: {row['Return_2Y_Pct']:7.2f}% | Conf: {row['Confidence']:5.1f}")
        
        print("\nDetailed Results:")
        print(uptrend.to_string(index=False))
    else:
        print("\nNo uptrend stocks found")

if __name__ == "__main__":
    main()
