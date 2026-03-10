#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
美股上涨周期筛选器
筛选标准：
1. 美股市值前100的股票
2. 过去2年（2024年2月至今）处于上涨周期
   - 更高的低点（Higher Lows）
   - 更高的高点（Higher Highs）
"""

import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import time
import warnings
import sys
warnings.filterwarnings('ignore')

# 设置stdout编码
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

def get_stock_data(ticker, start_date, end_date):
    """获取股票历史数据，带重试机制"""
    max_retries = 3
    for attempt in range(max_retries):
        try:
            stock = yf.Ticker(ticker)
            data = stock.history(start=start_date, end=end_date)
            if len(data) > 0:
                return data
            return None
        except Exception as e:
            if "Rate limited" in str(e) or "Too Many Requests" in str(e):
                wait_time = (attempt + 1) * 5  # 递增等待时间
                print(f"    Rate limited, waiting {wait_time}s...")
                time.sleep(wait_time)
            else:
                if attempt == max_retries - 1:
                    print(f"    Error after {max_retries} attempts: {e}")
                time.sleep(1)
    return None

def identify_pivots(prices, window=15):
    """
    识别价格转折点（高点和低点）
    window: 用于识别局部高低点的窗口大小
    """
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
    """
    分析是否处于上涨周期
    标准：
    - 更高的低点（Higher Lows）
    - 更高的高点（Higher Highs）
    
    返回：
    - is_uptrend: 是否处于上涨周期
    - confidence: 确认度评分（0-100）
    - details: 详细信息
    """
    if len(prices) < 60:  # 至少需要60个交易日
        return False, 0, "数据不足"
    
    pivot_highs, pivot_lows = identify_pivots(prices)
    
    if len(pivot_highs) < min_pivots or len(pivot_lows) < min_pivots:
        return False, 0, f"转折点不足（高点:{len(pivot_highs)}, 低点:{len(pivot_lows)}）"
    
    # 分析高低点趋势
    high_values = [h[1] for h in pivot_highs]
    low_values = [l[1] for l in pivot_lows]
    
    # 计算高低点是否符合上升趋势
    higher_highs_count = sum(1 for i in range(1, len(high_values)) if high_values[i] > high_values[i-1])
    higher_lows_count = sum(1 for i in range(1, len(low_values)) if low_values[i] > low_values[i-1])
    
    total_highs = len(high_values) - 1 if len(high_values) > 1 else 1
    total_lows = len(low_values) - 1 if len(low_values) > 1 else 1
    
    higher_highs_ratio = higher_highs_count / total_highs if total_highs > 0 else 0
    higher_lows_ratio = higher_lows_count / total_lows if total_lows > 0 else 0
    
    # 计算整体涨幅
    start_price = float(prices['Close'].iloc[0])
    end_price = float(prices['Close'].iloc[-1])
    total_return = (end_price - start_price) / start_price * 100
    
    # 确认度评分
    # 基于：
    # 1. Higher Highs比例（40%）
    # 2. Higher Lows比例（40%）
    # 3. 总收益率（20%）- 正收益加分
    
    confidence = (higher_highs_ratio * 40 + higher_lows_ratio * 40 + 
                  min(max(total_return, 0) / 100 * 20, 20))
    confidence = min(100, confidence)  # 最高100分
    
    is_uptrend = (higher_highs_ratio >= 0.6 and higher_lows_ratio >= 0.6 and total_return > 0)
    
    details = {
        'pivot_highs': len(pivot_highs),
        'pivot_lows': len(pivot_lows),
        'higher_highs_ratio': higher_highs_ratio,
        'higher_lows_ratio': higher_lows_ratio,
        'total_return': total_return,
        'start_price': start_price,
        'end_price': end_price
    }
    
    return is_uptrend, confidence, details

def main():
    # 设置时间范围（过去2年）
    end_date = datetime.now()
    start_date = end_date - timedelta(days=730)  # 2年
    
    print(f"分析时间范围: {start_date.strftime('%Y-%m-%d')} 至 {end_date.strftime('%Y-%m-%d')}")
    print("=" * 60)
    
    # 预定义的知名大盘股列表（美股市值前100）
    top_stocks = [
        ('AAPL', 'Apple Inc.'),
        ('MSFT', 'Microsoft Corporation'),
        ('GOOGL', 'Alphabet Inc.'),
        ('AMZN', 'Amazon.com Inc.'),
        ('NVDA', 'NVIDIA Corporation'),
        ('META', 'Meta Platforms Inc.'),
        ('TSLA', 'Tesla Inc.'),
        ('BRK-B', 'Berkshire Hathaway Inc.'),
        ('JPM', 'JPMorgan Chase & Co.'),
        ('V', 'Visa Inc.'),
        ('JNJ', 'Johnson & Johnson'),
        ('WMT', 'Walmart Inc.'),
        ('UNH', 'UnitedHealth Group Inc.'),
        ('MA', 'Mastercard Inc.'),
        ('PG', 'Procter & Gamble Co.'),
        ('HD', 'Home Depot Inc.'),
        ('CVX', 'Chevron Corporation'),
        ('MRK', 'Merck & Co. Inc.'),
        ('KO', 'Coca-Cola Co.'),
        ('PEP', 'PepsiCo Inc.'),
        ('ABBV', 'AbbVie Inc.'),
        ('AVGO', 'Broadcom Inc.'),
        ('COST', 'Costco Wholesale Corporation'),
        ('TMO', 'Thermo Fisher Scientific Inc.'),
        ('DIS', 'Walt Disney Co.'),
        ('ABT', 'Abbott Laboratories'),
        ('ACN', 'Accenture plc'),
        ('WFC', 'Wells Fargo & Co.'),
        ('CSCO', 'Cisco Systems Inc.'),
        ('VZ', 'Verizon Communications Inc.'),
        ('ADBE', 'Adobe Inc.'),
        ('CRM', 'Salesforce Inc.'),
        ('TXN', 'Texas Instruments Inc.'),
        ('BMY', 'Bristol-Myers Squibb Co.'),
        ('NEE', 'NextEra Energy Inc.'),
        ('PM', 'Philip Morris International Inc.'),
        ('RTX', 'RTX Corporation'),
        ('HON', 'Honeywell International Inc.'),
        ('UNP', 'Union Pacific Corporation'),
        ('NKE', 'Nike Inc.'),
        ('LIN', 'Linde plc'),
        ('LOW', 'Lowes Companies Inc.'),
        ('IBM', 'International Business Machines'),
        ('UPS', 'United Parcel Service Inc.'),
        ('QCOM', 'Qualcomm Inc.'),
        ('ORCL', 'Oracle Corporation'),
        ('AMGN', 'Amgen Inc.'),
        ('CAT', 'Caterpillar Inc.'),
        ('SPGI', 'S&P Global Inc.'),
        ('GS', 'Goldman Sachs Group Inc.'),
        ('SBUX', 'Starbucks Corporation'),
        ('INTU', 'Intuit Inc.'),
        ('DE', 'Deere & Co.'),
        ('BLK', 'BlackRock Inc.'),
        ('GILD', 'Gilead Sciences Inc.'),
        ('MDT', 'Medtronic plc'),
        ('T', 'AT&T Inc.'),
        ('PLD', 'Prologis Inc.'),
        ('BKNG', 'Booking Holdings Inc.'),
        ('SYK', 'Stryker Corporation'),
        ('ADI', 'Analog Devices Inc.'),
        ('LMT', 'Lockheed Martin Corporation'),
        ('DUK', 'Duke Energy Corporation'),
        ('USB', 'U.S. Bancorp'),
        ('AXP', 'American Express Co.'),
        ('NOW', 'ServiceNow Inc.'),
        ('SCHW', 'Charles Schwab Corporation'),
        ('ELV', 'Elevance Health Inc.'),
        ('AMAT', 'Applied Materials Inc.'),
        ('MU', 'Micron Technology Inc.'),
        ('MMC', 'Marsh & McLennan Companies Inc.'),
        ('PGR', 'Progressive Corporation'),
        ('SO', 'Southern Company'),
        ('CI', 'Cigna Corporation'),
        ('CVS', 'CVS Health Corporation'),
        ('TJX', 'TJX Companies Inc.'),
        ('REGN', 'Regeneron Pharmaceuticals Inc.'),
        ('BDX', 'Becton Dickinson and Co.'),
        ('ADP', 'Automatic Data Processing Inc.'),
        ('PFE', 'Pfizer Inc.'),
        ('C', 'Citigroup Inc.'),
        ('BSX', 'Boston Scientific Corporation'),
        ('PANW', 'Palo Alto Networks Inc.'),
        ('CB', 'Chubb Limited'),
        ('TMUS', 'T-Mobile US Inc.'),
        ('ZTS', 'Zoetis Inc.'),
        ('CME', 'CME Group Inc.'),
        ('FI', 'Fiserv Inc.'),
        ('LRCX', 'Lam Research Corporation'),
        ('HCA', 'HCA Healthcare Inc.'),
        ('PYPL', 'PayPal Holdings Inc.'),
        ('KLAC', 'KLA Corporation'),
        ('ETN', 'Eaton Corporation plc'),
        ('SNOW', 'Snowflake Inc.'),
        ('D', 'Dominion Energy Inc.'),
        ('ITW', 'Illinois Tool Works Inc.'),
        ('MCD', 'McDonalds Corporation'),
        ('SHW', 'Sherwin-Williams Co.'),
        ('APD', 'Air Products and Chemicals Inc.')
    ]
    
    results = []
    print(f"开始分析 {len(top_stocks)} 只股票...")
    print("=" * 60)
    
    for i, (ticker, company) in enumerate(top_stocks):
        try:
            print(f"\n[{i+1}/{len(top_stocks)}] 分析 {ticker} ({company})...")
            
            # 获取历史数据
            prices = get_stock_data(ticker, start_date, end_date)
            
            if prices is None or len(prices) == 0:
                print(f"    [WARN] 无法获取数据")
                continue
            
            # 分析上涨周期
            is_uptrend, confidence, details = analyze_uptrend(prices)
            
            current_price = float(prices['Close'].iloc[-1])
            
            result = {
                '股票代码': ticker,
                '公司名称': company,
                '当前价格': round(current_price, 2),
                '2年涨幅(%)': round(details['total_return'], 2),
                '上涨周期确认度': round(confidence, 1),
                '是否符合上涨周期': '是' if is_uptrend else '否',
                'Higher_Highs比例': round(details['higher_highs_ratio'] * 100, 1),
                'Higher_Lows比例': round(details['higher_lows_ratio'] * 100, 1),
                '转折点_高点数': details['pivot_highs'],
                '转折点_低点数': details['pivot_lows']
            }
            
            results.append(result)
            
            status = "[PASS] 符合" if is_uptrend else "[SKIP] 不符合"
            print(f"    {status} | 涨幅: {details['total_return']:.1f}% | 确认度: {confidence:.1f}")
            
            # 避免请求过快 - 增加延迟
            time.sleep(1.5)
            
        except Exception as e:
            print(f"    [ERROR] 分析失败: {e}")
            continue
    
    # 转换为DataFrame
    df_results = pd.DataFrame(results)
    
    # 筛选符合上涨周期的股票
    uptrend_stocks = df_results[df_results['是否符合上涨周期'] == '是'].copy()
    
    # 按确认度排序
    uptrend_stocks = uptrend_stocks.sort_values('上涨周期确认度', ascending=False)
    
    print("\n" + "=" * 80)
    print("分析完成!")
    print(f"总共分析: {len(df_results)} 只股票")
    print(f"符合上涨周期标准: {len(uptrend_stocks)} 只股票")
    print("=" * 80)
    
    # 保存结果
    # 1. 所有股票分析结果
    df_results.to_csv('us_stock_analysis_all.csv', index=False, encoding='utf-8-sig')
    print("\n所有股票分析结果已保存到: us_stock_analysis_all.csv")
    
    # 2. 符合上涨周期的股票
    if len(uptrend_stocks) > 0:
        uptrend_stocks.to_csv('us_stock_uptrend_results.csv', index=False, encoding='utf-8-sig')
        print(f"符合上涨周期的股票已保存到: us_stock_uptrend_results.csv")
        
        print("\n" + "=" * 80)
        print("符合上涨周期标准的股票列表:")
        print("=" * 80)
        display_cols = ['股票代码', '公司名称', '当前价格', '2年涨幅(%)', '上涨周期确认度']
        print(uptrend_stocks[display_cols].to_string(index=False))
    else:
        print("\n没有找到符合上涨周期标准的股票")
    
    return uptrend_stocks

if __name__ == "__main__":
    result = main()
