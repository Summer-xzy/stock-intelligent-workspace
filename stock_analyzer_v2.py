#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
美股上涨周期筛选器 - 高效版本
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
    try:
        stock = yf.Ticker(ticker)
        data = stock.history(start=start_date, end=end_date, auto_adjust=True)
        return data
    except Exception as e:
        return None

def identify_pivots(prices, window=12):
    """识别价格转折点"""
    highs = prices['High'].values.flatten()
    lows = prices['Low'].values.flatten()
    
    pivot_highs = []
    pivot_lows = []
    
    for i in range(window, len(prices) - window):
        # 局部高点
        is_high = all(highs[i] >= highs[i-j] for j in range(1, window+1)) and \
                  all(highs[i] >= highs[i+j] for j in range(1, window+1))
        if is_high:
            pivot_highs.append((i, float(highs[i])))
        
        # 局部低点
        is_low = all(lows[i] <= lows[i-j] for j in range(1, window+1)) and \
                 all(lows[i] <= lows[i+j] for j in range(1, window+1))
        if is_low:
            pivot_lows.append((i, float(lows[i])))
    
    return pivot_highs, pivot_lows

def analyze_uptrend(prices, min_pivots=3):
    """分析是否处于上涨周期"""
    if len(prices) < 60:
        return False, 0, {"error": "数据不足"}
    
    pivot_highs, pivot_lows = identify_pivots(prices)
    
    if len(pivot_highs) < min_pivots or len(pivot_lows) < min_pivots:
        return False, 0, {"error": f"转折点不足"}
    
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
    
    # 判断标准：Higher Highs >= 60%, Higher Lows >= 60%, 正收益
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
    
    print(f"分析时间: {start_date.strftime('%Y-%m-%d')} 至 {end_date.strftime('%Y-%m-%d')}")
    
    # 精选50只美股大盘股（市值最大的）
    stocks = [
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
    
    results = []
    print(f"\n开始分析 {len(stocks)} 只股票...\n")
    
    for i, (ticker, company) in enumerate(stocks):
        print(f"[{i+1}/{len(stocks)}] {ticker} - ", end="", flush=True)
        
        try:
            prices = get_stock_data(ticker, start_date, end_date)
            
            if prices is None or len(prices) == 0:
                print("数据获取失败")
                continue
            
            is_uptrend, confidence, details = analyze_uptrend(prices)
            
            if "error" in details:
                print(f"分析失败: {details['error']}")
                continue
            
            current_price = float(prices['Close'].iloc[-1])
            
            result = {
                '股票代码': ticker,
                '公司名称': company,
                '当前价格': round(current_price, 2),
                '2年涨幅_百分比': round(details['total_return'], 2),
                '上涨周期确认度': round(confidence, 1),
                '是否符合上涨周期': '是' if is_uptrend else '否',
                'Higher_Highs比例_百分比': round(details['higher_highs_ratio'] * 100, 1),
                'Higher_Lows比例_百分比': round(details['higher_lows_ratio'] * 100, 1)
            }
            
            results.append(result)
            
            status = "符合" if is_uptrend else "不符合"
            print(f"{status} (涨幅: {details['total_return']:.1f}%, 确认度: {confidence:.1f})")
            
            time.sleep(0.8)  # 适当延迟
            
        except Exception as e:
            print(f"错误: {str(e)[:50]}")
            continue
    
    # 保存结果
    df_results = pd.DataFrame(results)
    uptrend_stocks = df_results[df_results['是否符合上涨周期'] == '是'].copy()
    uptrend_stocks = uptrend_stocks.sort_values('上涨周期确认度', ascending=False)
    
    print(f"\n{'='*70}")
    print(f"分析完成! 共分析 {len(df_results)} 只股票")
    print(f"符合上涨周期: {len(uptrend_stocks)} 只")
    print(f"{'='*70}")
    
    # 保存文件
    df_results.to_csv('us_stock_analysis_all.csv', index=False, encoding='utf-8-sig')
    print("\n全部结果: us_stock_analysis_all.csv")
    
    if len(uptrend_stocks) > 0:
        uptrend_stocks.to_csv('us_stock_uptrend_results.csv', index=False, encoding='utf-8-sig')
        print("上涨周期股票: us_stock_uptrend_results.csv")
        
        print(f"\n{'='*70}")
        print("符合上涨周期标准的股票:")
        print(f"{'='*70}")
        display_df = uptrend_stocks[['股票代码', '公司名称', '当前价格', '2年涨幅_百分比', '上涨周期确认度']]
        print(display_df.to_string(index=False))
    
    return uptrend_stocks

if __name__ == "__main__":
    main()
