#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
富途OpenD 完整股票分析脚本
"""
import sys
sys.path.insert(0, '/Library/Frameworks/Python.framework/Versions/3.11/lib/python3.11/site-packages')

from futu import *
import json
import pandas as pd
import numpy as np

HOST = '127.0.0.1'
PORT = 11111

def get_klines(symbol, ktype=KLType.K_DAY, count=250):
    """获取K线数据"""
    quote_ctx = OpenQuoteContext(host=HOST, port=PORT)
    ret, data, page_req_key = quote_ctx.request_history_kline(
        symbol, 
        ktype=ktype,
        max_count=count
    )
    quote_ctx.close()
    
    if ret == RET_OK:
        return data
    else:
        return None

def calculate_all_indicators(df):
    """计算所有技术指标"""
    df = df.sort_values('time_key').reset_index(drop=True)
    
    # 均线
    for period in [5, 10, 20, 60, 120]:
        df[f'MA{period}'] = df['close'].rolling(window=period).mean()
        df[f'EMA{period}'] = df['close'].ewm(span=period, adjust=False).mean()
    
    # RSI多周期
    for p in [6, 12, 24]:
        delta = df['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=p).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=p).mean()
        rs = gain / loss
        df[f'RSI{p}'] = 100 - (100 / (1 + rs))
    
    # MACD
    ema_fast = df['close'].ewm(span=12, adjust=False).mean()
    ema_slow = df['close'].ewm(span=26, adjust=False).mean()
    df['DIF'] = ema_fast - ema_slow
    df['DEA'] = df['DIF'].ewm(span=9, adjust=False).mean()
    df['MACD'] = (df['DIF'] - df['DEA']) * 2
    
    # KDJ
    low_min = df['low'].rolling(window=9).min()
    high_max = df['high'].rolling(window=9).max()
    rsv = 100 * (df['close'] - low_min) / (high_max - low_min)
    df['K'] = rsv.ewm(com=2, adjust=False).mean()
    df['D'] = df['K'].ewm(com=2, adjust=False).mean()
    df['J'] = 3 * df['K'] - 2 * df['D']
    
    # CCI (使用std替代mad)
    tp = (df['high'] + df['low'] + df['close']) / 3
    ma_tp = tp.rolling(window=14).mean()
    md = tp.rolling(window=14).std() * 0.8  # 近似转换
    df['CCI'] = (tp - ma_tp) / (0.015 * md + 0.0001)
    
    return df

def fibonacci_analysis(df):
    """斐波那契分析"""
    high = df['high'].max()
    low = df['low'].min()
    current = df['close'].iloc[-1]
    
    # 52周高低点
    high_52w = df['high'].tail(250).max() if len(df) >= 250 else high
    low_52w = df['low'].tail(250).min() if len(df) >= 250 else low
    
    # 斐波那契回撤/扩展位
    diff = high_52w - low_52w
    fib_levels = {
        '0%': low_52w,
        '23.6%': low_52w + 0.236 * diff,
        '38.2%': low_52w + 0.382 * diff,
        '50.0%': low_52w + 0.500 * diff,
        '61.8%': low_52w + 0.618 * diff,
        '78.6%': low_52w + 0.786 * diff,
        '100%': high_52w,
        '161.8%': low_52w + 1.618 * diff,
    }
    
    # 当前位置
    position = (current - low_52w) / diff * 100 if diff > 0 else 0
    
    return {
        '52周高点': high_52w,
        '52周低点': low_52w,
        '当前价格': current,
        '斐波那契位': fib_levels,
        '当前位置%': position,
        '区间振幅%': (high_52w - low_52w) / low_52w * 100
    }

def generate_report(symbol, name):
    """生成完整分析报告"""
    print(f"正在获取 {symbol} ({name}) 数据...")
    
    # 获取K线
    data = get_klines(symbol, count=250)
    if data is None:
        return {"error": "获取数据失败"}
    
    # 计算指标
    df = calculate_all_indicators(data)
    latest = df.iloc[-1]
    
    # 斐波那契分析
    fib = fibonacci_analysis(df)
    
    # 趋势判断
    trend = ""
    if latest['close'] > latest['MA20'] > latest['MA60']:
        trend = "多头排列（强势上涨）"
    elif latest['close'] > latest['MA20']:
        trend = "短期强势"
    elif latest['close'] < latest['MA20'] < latest['MA60']:
        trend = "空头排列（弱势下跌）"
    else:
        trend = "震荡整理"
    
    # 找出最近的高低点日期
    high_idx = df['high'].idxmax()
    low_idx = df['low'].idxmin()
    recent_high_date = df.loc[high_idx, 'time_key']
    recent_low_date = df.loc[low_idx, 'time_key']
    
    # 时间周期分析（简化）
    from datetime import datetime
    today = pd.to_datetime(latest['time_key'])
    days_from_high = (today - pd.to_datetime(recent_high_date)).days
    days_from_low = (today - pd.to_datetime(recent_low_date)).days
    
    report = {
        "股票信息": {
            "代码": symbol,
            "名称": name,
            "最新日期": str(latest['time_key']),
            "最新价格": round(latest['close'], 2),
            "开盘价": round(latest['open'], 2),
            "最高价": round(latest['high'], 2),
            "最低价": round(latest['low'], 2),
            "成交量": int(latest['volume']),
            "换手率%": round(latest['turnover_rate'] * 100, 2) if 'turnover_rate' in latest else None,
            "涨跌幅%": round(latest['change_rate'], 2) if 'change_rate' in latest else None,
        },
        "均线系统": {
            "MA5": round(latest['MA5'], 2),
            "MA10": round(latest['MA10'], 2),
            "MA20": round(latest['MA20'], 2),
            "MA60": round(latest['MA60'], 2),
            "MA120": round(latest['MA120'], 2),
            "EMA20": round(latest['EMA20'], 2),
            "EMA60": round(latest['EMA60'], 2),
            "趋势判断": trend,
        },
        "技术指标": {
            "RSI6": round(latest['RSI6'], 2),
            "RSI12": round(latest['RSI12'], 2),
            "RSI24": round(latest['RSI24'], 2),
            "DIF": round(latest['DIF'], 3),
            "DEA": round(latest['DEA'], 3),
            "MACD": round(latest['MACD'], 3),
            "K": round(latest['K'], 2),
            "D": round(latest['D'], 2),
            "J": round(latest['J'], 2),
            "CCI": round(latest['CCI'], 2),
        },
        "斐波那契分析": fib,
        "时间周期": {
            "最近高点日期": str(recent_high_date),
            "最近低点日期": str(recent_low_date),
            "距高点天数": days_from_high,
            "距低点天数": days_from_low,
        }
    }
    
    return report

if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser()
    parser.add_argument('--stock', default='SH.688305', help='股票代码')
    parser.add_argument('--name', default='科德数控', help='股票名称')
    args = parser.parse_args()
    
    report = generate_report(args.stock, args.name)
    print(json.dumps(report, indent=2, ensure_ascii=False, default=str))
