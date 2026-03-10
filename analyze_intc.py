import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# 获取英特尔数据
ticker = 'INTC'
stock = yf.Ticker(ticker)

# 获取历史数据（2年）
end_date = datetime.now()
start_date = end_date - timedelta(days=730)
data = stock.history(start=start_date, end=end_date)

# 基本信息
info = stock.info
current_price = data['Close'].iloc[-1]
prev_close = data['Close'].iloc[-2]
change = current_price - prev_close
change_pct = (change / prev_close) * 100
volume = data['Volume'].iloc[-1]
avg_volume = data['Volume'].mean()

# 52周高低
high_52w = data['High'].max()
low_52w = data['Low'].min()

# 近期高低（3个月）
recent_data = data.tail(60)
recent_high = recent_data['High'].max()
recent_low = recent_data['Low'].min()

# 市值
market_cap = info.get('marketCap', 0) / 1e9

print('=== 基本信息 ===')
print(f'股票代码: {ticker}')
print(f'公司名称: Intel Corporation')
print(f'当前价格: ${current_price:.2f}')
print(f'今日涨跌: {change:+.2f} ({change_pct:+.2f}%)')
print(f'成交量: {volume:,.0f}')
print(f'平均成交量: {avg_volume:,.0f}')
print(f'市值: ${market_cap:.2f}B')
print(f'52周高点: ${high_52w:.2f}')
print(f'52周低点: ${low_52w:.2f}')
print(f'近期高点: ${recent_high:.2f}')
print(f'近期低点: ${recent_low:.2f}')

# 均线系统
ma20 = data['Close'].rolling(20).mean().iloc[-1]
ma60 = data['Close'].rolling(60).mean().iloc[-1]
ma120 = data['Close'].rolling(120).mean().iloc[-1]

ema20 = data['Close'].ewm(span=20).mean().iloc[-1]
ema60 = data['Close'].ewm(span=60).mean().iloc[-1]
ema120 = data['Close'].ewm(span=120).mean().iloc[-1]

print('\n=== 均线系统 ===')
print(f'MA20: ${ma20:.2f}')
print(f'MA60: ${ma60:.2f}')
print(f'MA120: ${ma120:.2f}')
print(f'EMA20: ${ema20:.2f}')
print(f'EMA60: ${ema60:.2f}')
print(f'EMA120: ${ema120:.2f}')

# 判断趋势
ma_trend = 'UP' if ma20 > ma60 else 'DOWN'
price_vs_ma20 = 'ABOVE' if current_price > ma20 else 'BELOW'
price_vs_ma60 = 'ABOVE' if current_price > ma60 else 'BELOW'
price_vs_ma120 = 'ABOVE' if current_price > ma120 else 'BELOW'

print(f'价格 vs MA20: {price_vs_ma20}')
print(f'价格 vs MA60: {price_vs_ma60}')
print(f'价格 vs MA120: {price_vs_ma120}')

# MACD
exp1 = data['Close'].ewm(span=12).mean()
exp2 = data['Close'].ewm(span=26).mean()
macd = exp1 - exp2
signal = macd.ewm(span=9).mean()
macd_hist = macd - signal

print('\n=== MACD ===')
print(f'MACD: {macd.iloc[-1]:.3f}')
print(f'Signal: {signal.iloc[-1]:.3f}')
print(f'Histogram: {macd_hist.iloc[-1]:.3f}')

# RSI
def calculate_rsi(prices, period=14):
    delta = prices.diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
    rs = gain / loss
    rsi = 100 - (100 / (1 + rs))
    return rsi

rsi6 = calculate_rsi(data['Close'], 6).iloc[-1]
rsi12 = calculate_rsi(data['Close'], 12).iloc[-1]
rsi24 = calculate_rsi(data['Close'], 24).iloc[-1]

print('\n=== RSI ===')
print(f'RSI6: {rsi6:.1f}')
print(f'RSI12: {rsi12:.1f}')
print(f'RSI24: {rsi24:.1f}')

# CCI
def calculate_cci(high, low, close, period=20):
    tp = (high + low + close) / 3
    sma_tp = tp.rolling(window=period).mean()
    mean_dev = tp.rolling(window=period).apply(lambda x: np.abs(x - x.mean()).mean())
    cci = (tp - sma_tp) / (0.015 * mean_dev)
    return cci

cci = calculate_cci(data['High'], data['Low'], data['Close']).iloc[-1]
print(f'\nCCI: {cci:.1f}')

# 斐波那契扩展位计算
# 长期：52周低点为0%，最近高点为100%
recent_pivot_high = data['High'].tail(120).max()
recent_pivot_low = data['Low'].tail(120).min()

fib_range = recent_pivot_high - low_52w
print('\n=== 斐波那契扩展位（长期） ===')
print(f'0% (52周低点): ${low_52w:.2f}')
print(f'23.6%: ${low_52w + fib_range * 0.236:.2f}')
print(f'38.2%: ${low_52w + fib_range * 0.382:.2f}')
print(f'50.0%: ${low_52w + fib_range * 0.5:.2f}')
print(f'61.8%: ${low_52w + fib_range * 0.618:.2f}')
print(f'100% (近期高点): ${recent_pivot_high:.2f}')
print(f'161.8%: ${low_52w + fib_range * 1.618:.2f}')

print(f'\n当前价格 ${current_price:.2f} 所处位置:')
position_pct = (current_price - low_52w) / fib_range * 100
print(f'距离52周低点: {position_pct:.1f}%')
