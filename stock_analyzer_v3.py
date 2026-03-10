#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
美股上涨周期筛选器 - 批量下载版本
"""

import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

def identify_pivots(prices, window=12):
    """识别价格转折点"""
    highs = prices['High'].values.flatten()
    lows = prices['Low'].values.flatten()
    
    pivot_highs = []
    pivot_lows = []
    
    for i in range(window, len(prices) - window):
        # 局部高点
        is_high = True
        for j in range(1, window+1):
            if highs[i] < highs[i-j] or highs[i] < highs[i+j]:
                is_high = False
                break
        if is_high:
            pivot_highs.append((i, float(highs[i])))
        
        # 局部低点
        is_low = True
        for j in range(1, window+1):
            if lows[i] > lows[i-j] or lows[i] > lows[i+j]:
                is_low = False
                break
        if is_low:
            pivot_lows.append((i, float(lows[i])))
    
    return pivot_highs, pivot_lows

def analyze_uptrend(prices, min_pivots=3):
    """分析是否处于上涨周期"""
    if len(prices) < 60:
        return False, 0, {"error": "数据不足"}
    
    pivot_highs, pivot_lows = identify_pivots(prices, window=12)
    
    if len(pivot_highs) < min_pivots or len(pivot_lows) < min_pivots:
        return False, 0, {"error": f"转折点不足: H={len(pivot_highs)}, L={len(pivot_lows)}"}
    
    high_values = [h[1] for h in pivot_highs]
    low_values = [l[1] for l in pivot_lows]
    
    # 计算Higher Highs和Higher Lows比例
    higher_highs_count = sum(1 for i in range(1, len(high_values)) if high_values[i] > high_values[i-1])
    higher_lows_count = sum(1 for i in range(1, len(low_values)) if low_values[i] > low_values[i-1])
    
    total_highs = max(len(high_values) - 1, 1)
    total_lows = max(len(low_values) - 1, 1)
    
    higher_highs_ratio = higher_highs_count / total_highs
    higher_lows_ratio = higher_lows_count / total_lows
    
    # 计算整体涨幅
    start_price = float(prices['Close'].iloc[0])
    end_price = float(prices['Close'].iloc[-1])
    total_return = (end_price - start_price) / start_price * 100
    
    # 确认度评分
    confidence = (higher_highs_ratio * 40 + higher_lows_ratio * 40 + min(max(total_return, 0) / 100 * 20, 20))
    confidence = min(100, confidence)
    
    # 判断标准
    is_uptrend = (higher_highs_ratio >= 0.6 and higher_lows_ratio >= 0.6 and total_return > 0)
    
    return is_uptrend, confidence, {
        'pivot_highs': len(pivot_highs),
        'pivot_lows': len(pivot_lows),
        'higher_highs_ratio': higher_highs_ratio,
        'higher_lows_ratio': higher_lows_ratio,
        'total_return': total_return,
        'start_price': start_price,
        'end_price': end_price
    }

def main():
    end_date = datetime.now()
    start_date = end_date - timedelta(days=730)
    
    print(f"Analysis Period: {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}")
    
    # 50只美股大盘股
    stock_list = [
        ('AAPL', 'Apple Inc.'),
        ('MSFT', 'Microsoft Corporation'),
        ('GOOGL', 'Alphabet Inc.'),
        ('AMZN', 'Amazon.com Inc.'),
        ('NVDA', 'NVIDIA Corporation'),
        ('META', 'Meta Platforms Inc.'),
        ('TSLA', 'Tesla Inc.'),
        ('BRK-B', 'Berkshire Hathaway'),
        ('JPM', 'JPMorgan Chase'),
        ('V', 'Visa Inc.'),
        ('JNJ', 'Johnson & Johnson'),
        ('WMT', 'Walmart Inc.'),
        ('UNH', 'UnitedHealth Group'),
        ('MA', 'Mastercard Inc.'),
        ('PG', 'Procter & Gamble'),
        ('HD', 'Home Depot'),
        ('CVX', 'Chevron Corporation'),
        ('MRK', 'Merck & Co.'),
        ('KO', 'Coca-Cola Co.'),
        ('PEP', 'PepsiCo Inc.'),
        ('ABBV', 'AbbVie Inc.'),
        ('AVGO', 'Broadcom Inc.'),
        ('COST', 'Costco Wholesale'),
        ('TMO', 'Thermo Fisher Scientific'),
        ('DIS', 'Walt Disney Co.'),
        ('ABT', 'Abbott Laboratories'),
        ('ACN', 'Accenture plc'),
        ('WFC', 'Wells Fargo'),
        ('CSCO', 'Cisco Systems'),
        ('VZ', 'Verizon Communications'),
        ('ADBE', 'Adobe Inc.'),
        ('CRM', 'Salesforce Inc.'),
        ('TXN', 'Texas Instruments'),
        ('BMY', 'Bristol-Myers Squibb'),
        ('NEE', 'NextEra Energy'),
        ('PM', 'Philip Morris International'),
        ('RTX', 'RTX Corporation'),
        ('HON', 'Honeywell International'),
        ('UNP', 'Union Pacific'),
        ('NKE', 'Nike Inc.'),
        ('LIN', 'Linde plc'),
        ('LOW', 'Lowes Companies'),
        ('IBM', 'IBM Corporation'),
        ('UPS', 'United Parcel Service'),
        ('QCOM', 'Qualcomm Inc.'),
        ('ORCL', 'Oracle Corporation'),
        ('AMGN', 'Amgen Inc.'),
        ('CAT', 'Caterpillar Inc.'),
        ('SPGI', 'S&P Global Inc.'),
        ('GS', 'Goldman Sachs'),
        ('SBUX', 'Starbucks Corporation')
    ]
    
    tickers = [s[0] for s in stock_list]
    company_map = dict(stock_list)
    
    print(f"\nDownloading data for {len(tickers)} stocks...")
    
    # 批量下载数据
    try:
        data = yf.download(tickers, start=start_date, end=end_date, group_by='ticker', progress=True)
        print("\nData download completed!")
    except Exception as e:
        print(f"Download error: {e}")
        return
    
    results = []
    failed_stocks = []
    
    print("\nAnalyzing stocks...")
    print("-" * 80)
    
    for ticker in tickers:
        try:
            # 处理单只股票数据
            if len(tickers) == 1:
                stock_data = data
            else:
                if ticker not in data.columns.levels[0]:
                    failed_stocks.append(ticker)
                    continue
                stock_data = data[ticker]
            
            if stock_data.empty or len(stock_data) < 60:
                failed_stocks.append(ticker)
                continue
            
            is_uptrend, confidence, details = analyze_uptrend(stock_data)
            
            if "error" in details:
                failed_stocks.append(f"{ticker}: {details['error']}")
                continue
            
            current_price = float(stock_data['Close'].iloc[-1])
            
            result = {
                'Ticker': ticker,
                'Company': company_map.get(ticker, ''),
                'Current_Price': round(current_price, 2),
                '2Y_Return_%': round(details['total_return'], 2),
                'Uptrend_Confidence': round(confidence, 1),
                'Is_Uptrend': 'Yes' if is_uptrend else 'No',
                'Higher_Highs_%': round(details['higher_highs_ratio'] * 100, 1),
                'Higher_Lows_%': round(details['higher_lows_ratio'] * 100, 1),
                'Pivot_Highs': details['pivot_highs'],
                'Pivot_Lows': details['pivot_lows']
            }
            
            results.append(result)
            
            status = "PASS" if is_uptrend else "FAIL"
            print(f"{ticker:6} | {status:4} | Return: {details['total_return']:7.2f}% | Confidence: {confidence:5.1f}")
            
        except Exception as e:
            failed_stocks.append(f"{ticker}: {str(e)[:30]}")
            continue
    
    # 保存结果
    df_results = pd.DataFrame(results)
    uptrend_stocks = df_results[df_results['Is_Uptrend'] == 'Yes'].copy()
    uptrend_stocks = uptrend_stocks.sort_values('Uptrend_Confidence', ascending=False)
    
    print("\n" + "=" * 80)
    print(f"ANALYSIS COMPLETE")
    print(f"Total analyzed: {len(df_results)} stocks")
    print(f"Uptrend stocks: {len(uptrend_stocks)} stocks")
    if failed_stocks:
        print(f"Failed: {len(failed_stocks)} stocks")
    print("=" * 80)
    
    # 保存到CSV
    df_results.to_csv('us_stock_analysis_all.csv', index=False, encoding='utf-8-sig')
    print("\nAll results saved to: us_stock_analysis_all.csv")
    
    if len(uptrend_stocks) > 0:
        uptrend_stocks.to_csv('us_stock_uptrend_results.csv', index=False, encoding='utf-8-sig')
        print("Uptrend stocks saved to: us_stock_uptrend_results.csv")
        
        print("\n" + "=" * 80)
        print("STOCKS IN UPTREND (Higher Lows & Higher Highs):")
        print("=" * 80)
        display_cols = ['Ticker', 'Company', 'Current_Price', '2Y_Return_%', 'Uptrend_Confidence']
        print(uptrend_stocks[display_cols].to_string(index=False))
        
        print("\n" + "-" * 80)
        print("Top 5 Uptrend Stocks:")
        for idx, row in uptrend_stocks.head(5).iterrows():
            print(f"  {row['Ticker']:6} - {row['Company']:30} | "
                  f"Price: ${row['Current_Price']:8.2f} | "
                  f"Return: {row['2Y_Return_%']:7.2f}% | "
                  f"Confidence: {row['Uptrend_Confidence']:5.1f}")
    else:
        print("\nNo stocks found in uptrend pattern.")
    
    if failed_stocks:
        print("\n" + "-" * 80)
        print(f"Failed to analyze: {', '.join(failed_stocks[:5])}")
        if len(failed_stocks) > 5:
            print(f"... and {len(failed_stocks) - 5} more")

if __name__ == "__main__":
    main()
