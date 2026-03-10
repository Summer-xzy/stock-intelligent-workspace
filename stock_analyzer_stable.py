#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
美股上涨周期筛选器 - 稳定版本
使用单只下载，更长等待时间
"""

import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import time
import warnings
warnings.filterwarnings('ignore')

def get_stock_data(ticker, start_date, end_date):
    """获取股票历史数据"""
    max_retries = 3
    for attempt in range(max_retries):
        try:
            stock = yf.Ticker(ticker)
            data = stock.history(start=start_date, end=end_date, period="1d")
            if data is not None and len(data) > 0:
                return data
        except Exception as e:
            if "Rate" in str(e) or "Too Many" in str(e):
                wait = 10 + attempt * 10
                print(f"      Rate limit, wait {wait}s...")
                time.sleep(wait)
            else:
                time.sleep(2)
    return None

def identify_pivots(prices, window=15):
    """识别价格转折点"""
    highs = prices['High'].values.flatten()
    lows = prices['Low'].values.flatten()
    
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
    
    return pivot_highs, pivot_lows

def analyze_uptrend(prices, min_pivots=3):
    """分析是否处于上涨周期"""
    if len(prices) < 50:
        return False, 0, {"error": "数据不足"}
    
    pivot_highs, pivot_lows = identify_pivots(prices)
    
    if len(pivot_highs) < min_pivots or len(pivot_lows) < min_pivots:
        return False, 0, {"error": f"转折点不足"}
    
    high_values = [h[1] for h in pivot_highs]
    low_values = [l[1] for l in pivot_lows]
    
    higher_highs_count = sum(1 for i in range(1, len(high_values)) if high_values[i] > high_values[i-1])
    higher_lows_count = sum(1 for i in range(1, len(low_values)) if low_values[i] > low_values[i-1])
    
    total_highs = max(len(high_values) - 1, 1)
    total_lows = max(len(low_values) - 1, 1)
    
    higher_highs_ratio = higher_highs_count / total_highs
    higher_lows_ratio = higher_lows_count / total_lows
    
    start_price = float(prices['Close'].iloc[0])
    end_price = float(prices['Close'].iloc[-1])
    total_return = (end_price - start_price) / start_price * 100
    
    # 确认度评分
    confidence = (higher_highs_ratio * 40 + higher_lows_ratio * 40 + min(max(total_return, 0) / 100 * 20, 20))
    confidence = min(100, confidence)
    
    is_uptrend = (higher_highs_ratio >= 0.6 and higher_lows_ratio >= 0.6 and total_return > 0)
    
    return is_uptrend, confidence, {
        'higher_highs_ratio': higher_highs_ratio,
        'higher_lows_ratio': higher_lows_ratio,
        'total_return': total_return,
        'start_price': start_price,
        'end_price': end_price
    }

def main():
    end_date = datetime.now()
    start_date = end_date - timedelta(days=730)
    
    print(f"分析期间: {start_date.strftime('%Y-%m-%d')} 至 {end_date.strftime('%Y-%m-%d')}")
    
    # 精选30只最具代表性的美股大盘股
    stocks = [
        ('AAPL', 'Apple'),
        ('MSFT', 'Microsoft'),
        ('GOOGL', 'Alphabet'),
        ('AMZN', 'Amazon'),
        ('NVDA', 'NVIDIA'),
        ('META', 'Meta'),
        ('TSLA', 'Tesla'),
        ('BRK-B', 'Berkshire Hathaway'),
        ('JPM', 'JPMorgan'),
        ('V', 'Visa'),
        ('JNJ', 'Johnson & Johnson'),
        ('WMT', 'Walmart'),
        ('UNH', 'UnitedHealth'),
        ('MA', 'Mastercard'),
        ('PG', 'Procter & Gamble'),
        ('HD', 'Home Depot'),
        ('CVX', 'Chevron'),
        ('MRK', 'Merck'),
        ('KO', 'Coca-Cola'),
        ('PEP', 'PepsiCo'),
        ('ABBV', 'AbbVie'),
        ('AVGO', 'Broadcom'),
        ('COST', 'Costco'),
        ('TMO', 'Thermo Fisher'),
        ('DIS', 'Disney'),
        ('ADBE', 'Adobe'),
        ('CRM', 'Salesforce'),
        ('NKE', 'Nike'),
        ('ORCL', 'Oracle'),
        ('ACN', 'Accenture')
    ]
    
    results = []
    failed = []
    
    print(f"\n开始分析 {len(stocks)} 只股票...")
    print("-" * 70)
    
    for i, (ticker, company) in enumerate(stocks):
        print(f"[{i+1:2}/{len(stocks)}] {ticker:6} - ", end="", flush=True)
        
        try:
            prices = get_stock_data(ticker, start_date, end_date)
            
            if prices is None or len(prices) < 50:
                print("获取数据失败")
                failed.append(ticker)
                time.sleep(3)
                continue
            
            is_uptrend, confidence, details = analyze_uptrend(prices)
            
            if "error" in details:
                print(f"分析失败: {details['error']}")
                failed.append(ticker)
                time.sleep(3)
                continue
            
            current_price = float(prices['Close'].iloc[-1])
            
            result = {
                'Ticker': ticker,
                'Company': company,
                'Current_Price': round(current_price, 2),
                'Return_2Y_Pct': round(details['total_return'], 2),
                'Confidence': round(confidence, 1),
                'Is_Uptrend': is_uptrend,
                'Higher_Highs_Pct': round(details['higher_highs_ratio'] * 100, 1),
                'Higher_Lows_Pct': round(details['higher_lows_ratio'] * 100, 1)
            }
            
            results.append(result)
            
            status = "符合" if is_uptrend else "不符合"
            print(f"{status} | 涨幅: {details['total_return']:7.2f}% | 确认度: {confidence:5.1f}")
            
            time.sleep(3)  # 等待3秒避免触发速率限制
            
        except Exception as e:
            print(f"错误: {str(e)[:40]}")
            failed.append(ticker)
            time.sleep(3)
            continue
    
    # 处理结果
    df_results = pd.DataFrame(results)
    
    if len(df_results) == 0:
        print("\n没有成功获取任何数据")
        return
    
    uptrend = df_results[df_results['Is_Uptrend'] == True].copy()
    uptrend = uptrend.sort_values('Confidence', ascending=False)
    
    print("\n" + "=" * 70)
    print(f"分析完成!")
    print(f"成功分析: {len(df_results)} 只股票")
    print(f"符合上涨周期: {len(uptrend)} 只股票")
    if failed:
        print(f"失败: {len(failed)} 只 ({', '.join(failed)})")
    print("=" * 70)
    
    # 保存结果
    df_results.to_csv('us_stock_analysis_all.csv', index=False, encoding='utf-8-sig')
    print("\n全部结果: us_stock_analysis_all.csv")
    
    if len(uptrend) > 0:
        uptrend.to_csv('us_stock_uptrend_results.csv', index=False, encoding='utf-8-sig')
        print("上涨周期股票: us_stock_uptrend_results.csv")
        
        print("\n" + "=" * 70)
        print("符合上涨周期标准的股票 (Higher Lows & Higher Highs):")
        print("=" * 70)
        
        for idx, row in uptrend.iterrows():
            print(f"  {row['Ticker']:6} | {row['Company']:20} | "
                  f"${row['Current_Price']:8.2f} | "
                  f"2年涨幅: {row['Return_2Y_Pct']:7.2f}% | "
                  f"确认度: {row['Confidence']:5.1f}")
        
        print("\n详细数据:")
        print(uptrend[['Ticker', 'Company', 'Current_Price', 'Return_2Y_Pct', 'Confidence', 'Higher_Highs_Pct', 'Higher_Lows_Pct']].to_string(index=False))
    else:
        print("\n没有找到符合上涨周期标准的股票")

if __name__ == "__main__":
    main()
