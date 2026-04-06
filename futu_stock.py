#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
富途OpenD 股票数据获取脚本
"""
import sys
sys.path.insert(0, '/Library/Frameworks/Python.framework/Versions/3.11/lib/python3.11/site-packages')

from futu import *
import json

# OpenD 配置
HOST = '127.0.0.1'
PORT = 11111

# 股票代码配置
# 美股: US.代码 (如 US.INTC)
# A股: SH.代码 或 SZ.代码 (如 SH.688305)
STOCKS = {
    'INTC': 'US.INTC',      # 英特尔
    '688305': 'SH.688305',  # 科德数控
}

def get_stock_quote(symbol):
    """获取实时报价"""
    quote_ctx = OpenQuoteContext(host=HOST, port=PORT)
    ret, data = quote_ctx.get_stock_quote([symbol])
    quote_ctx.close()
    
    if ret == RET_OK:
        return data.to_dict('records')[0]
    else:
        return {'error': data}

def get_klines(symbol, ktype=KLType.K_DAY, count=60):
    """获取K线数据"""
    quote_ctx = OpenQuoteContext(host=HOST, port=PORT)
    ret, data, page_req_key = quote_ctx.request_history_kline(
        symbol, 
        ktype=ktype,
        max_count=count
    )
    quote_ctx.close()
    
    if ret == RET_OK:
        return data.to_dict('records')
    else:
        return {'error': data}

def calculate_ma(data, periods=[5, 10, 20, 60, 120]):
    """计算移动平均线"""
    import pandas as pd
    df = pd.DataFrame(data)
    df = df.sort_values('time_key')
    
    for period in periods:
        df[f'MA{period}'] = df['close'].rolling(window=period).mean()
        df[f'EMA{period}'] = df['close'].ewm(span=period, adjust=False).mean()
    
    return df.to_dict('records')

def calculate_rsi(data, period=14):
    """计算RSI"""
    import pandas as pd
    import numpy as np
    
    df = pd.DataFrame(data)
    df = df.sort_values('time_key')
    
    delta = df['close'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
    rs = gain / loss
    df['RSI'] = 100 - (100 / (1 + rs))
    
    # 多周期RSI
    for p in [6, 12, 24]:
        delta = df['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=p).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=p).mean()
        rs = gain / loss
        df[f'RSI{p}'] = 100 - (100 / (1 + rs))
    
    return df.to_dict('records')

def calculate_macd(data, fast=12, slow=26, signal=9):
    """计算MACD"""
    import pandas as pd
    
    df = pd.DataFrame(data)
    df = df.sort_values('time_key')
    
    ema_fast = df['close'].ewm(span=fast, adjust=False).mean()
    ema_slow = df['close'].ewm(span=slow, adjust=False).mean()
    df['DIF'] = ema_fast - ema_slow
    df['DEA'] = df['DIF'].ewm(span=signal, adjust=False).mean()
    df['MACD'] = (df['DIF'] - df['DEA']) * 2
    
    return df.to_dict('records')

if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser()
    parser.add_argument('--stock', default='US.INTC', help='股票代码')
    parser.add_argument('--klines', action='store_true', help='获取K线')
    parser.add_argument('--indicators', action='store_true', help='计算指标')
    args = parser.parse_args()
    
    print(f"正在获取 {args.stock} 数据...")
    
    # 获取实时报价
    quote = get_stock_quote(args.stock)
    print("\n=== 实时报价 ===")
    print(json.dumps(quote, indent=2, ensure_ascii=False, default=str))
    
    if args.klines or args.indicators:
        # 获取K线
        klines = get_klines(args.stock, count=120)
        
        if args.indicators and 'error' not in klines:
            # 计算指标
            klines = calculate_ma(klines)
            klines = calculate_rsi(klines)
            klines = calculate_macd(klines)
            
            # 只输出最新的数据
            latest = klines[-1] if klines else {}
            print("\n=== 最新技术指标 ===")
            print(json.dumps(latest, indent=2, ensure_ascii=False, default=str))
        elif 'error' not in klines:
            print(f"\n=== K线数据 ({len(klines)}条) ===")
            print(json.dumps(klines[-5:], indent=2, ensure_ascii=False, default=str))
