import yfinance as yf
import pandas as np
import numpy as np

# 获取英特尔数据
ticker = yf.Ticker('INTC')
info = ticker.info

# 获取1年历史数据
hist = ticker.history(period="1y")
current_price = info.get('currentPrice', 0)
if current_price == 0:
    current_price = hist['Close'].iloc[-1]

print("=" * 70)
print("英特尔 (Intel / INTC) 完整技术分析 - v1.4 模板")
print("=" * 70)

# 基本信息
print(f"\n【基本信息】")
print(f"名称: {info.get('longName', 'Intel Corporation')}")
print(f"当前价格: ${current_price:.2f}")
change_pct = info.get('regularMarketChangePercent', 0)
print(f"今日涨跌: {change_pct:+.2f}%")
print(f"52周最高: ${info.get('fiftyTwoWeekHigh', hist['High'].max()):.2f}")
print(f"52周最低: ${info.get('fiftyTwoWeekLow', hist['Low'].min()):.2f}")
market_cap = info.get('marketCap', 0)
if market_cap:
    print(f"市值: ${market_cap/1e9:.0f}B")
print(f"市盈率(TTM): {info.get('trailingPE', 'N/A')}")

# 计算技术指标
def calculate_rsi(data, period=14):
    delta = data.diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
    rs = gain / loss
    rsi = 100 - (100 / (1 + rs))
    return rsi

def calculate_macd(data, fast=12, slow=26, signal=9):
    ema_fast = data.ewm(span=fast, adjust=False).mean()
    ema_slow = data.ewm(span=slow, adjust=False).mean()
    macd = ema_fast - ema_slow
    signal_line = macd.ewm(span=signal, adjust=False).mean()
    histogram = macd - signal_line
    return macd, signal_line, histogram

def calculate_kdj(data, n=9):
    low_list = data['Low'].rolling(window=n, min_periods=n).min()
    high_list = data['High'].rolling(window=n, min_periods=n).max()
    rsv = (data['Close'] - low_list) / (high_list - low_list) * 100
    k = rsv.ewm(com=2, adjust=False).mean()
    d = k.ewm(com=2, adjust=False).mean()
    j = 3 * k - 2 * d
    return k, d, j

def calculate_cci(data, n=20):
    tp = (data['High'] + data['Low'] + data['Close']) / 3
    sma_tp = tp.rolling(window=n).mean()
    mad = tp.rolling(window=n).apply(lambda x: np.abs(x - x.mean()).mean())
    cci = (tp - sma_tp) / (0.015 * mad)
    return cci

# 计算指标
hist['RSI6'] = calculate_rsi(hist['Close'], 6)
hist['RSI12'] = calculate_rsi(hist['Close'], 12)
hist['RSI24'] = calculate_rsi(hist['Close'], 24)
hist['MACD'], hist['MACD_Signal'], hist['MACD_Hist'] = calculate_macd(hist['Close'])
hist['K'], hist['D'], hist['J'] = calculate_kdj(hist)
hist['CCI'] = calculate_cci(hist)

# 计算均线
hist['MA20'] = hist['Close'].rolling(window=20).mean()
hist['MA60'] = hist['Close'].rolling(window=60).mean()
hist['MA120'] = hist['Close'].rolling(window=120).mean()
hist['EMA20'] = hist['Close'].ewm(span=20, adjust=False).mean()
hist['EMA60'] = hist['Close'].ewm(span=60, adjust=False).mean()
hist['EMA120'] = hist['Close'].ewm(span=120, adjust=False).mean()

# 移动平均线
print(f"\n【移动平均线】")
print(f"MA20: {hist['MA20'].iloc[-1]:.2f}")
print(f"MA60: {hist['MA60'].iloc[-1]:.2f}")
print(f"MA120: {hist['MA120'].iloc[-1]:.2f}")
print(f"EMA20: {hist['EMA20'].iloc[-1]:.2f}")
print(f"EMA60: {hist['EMA60'].iloc[-1]:.2f}")
print(f"EMA120: {hist['EMA120'].iloc[-1]:.2f}")

# 关键高低点
year_high = hist['High'].max()
year_low = hist['Low'].min()
high_idx = hist['High'].idxmax()
low_idx = hist['Low'].idxmin()

print(f"\n【关键高低点】")
print(f"1年最高点: ${year_high:.2f} ({high_idx.strftime('%Y-%m-%d')})")
print(f"1年最低点: ${year_low:.2f} ({low_idx.strftime('%Y-%m-%d')})")

# 斐波那契回撤位
diff = year_high - year_low
print(f"\n【斐波那契回撤位】")
print(f"0% (高点): {year_high:.2f}")
print(f"23.6%: {year_low + diff * 0.764:.2f}")
print(f"38.2%: {year_low + diff * 0.618:.2f}")
print(f"50%: {year_low + diff * 0.5:.2f}")
print(f"61.8%: {year_low + diff * 0.382:.2f}")
print(f"78.6%: {year_low + diff * 0.214:.2f}")
print(f"100% (低点): {year_low:.2f}")

current_retrace = (year_high - current_price) / diff * 100
print(f"\n当前已回撤: {current_retrace:.1f}%")

# 当前指标值
print(f"\n【当前指标值】")
print(f"RSI6: {hist['RSI6'].iloc[-1]:.1f}")
print(f"RSI12: {hist['RSI12'].iloc[-1]:.1f}")
print(f"RSI24: {hist['RSI24'].iloc[-1]:.1f}")
print(f"MACD: {hist['MACD'].iloc[-1]:.3f}")
print(f"MACD信号: {hist['MACD_Signal'].iloc[-1]:.3f}")
print(f"MACD柱: {hist['MACD_Hist'].iloc[-1]:.3f}")
print(f"K: {hist['K'].iloc[-1]:.1f}")
print(f"D: {hist['D'].iloc[-1]:.1f}")
print(f"J: {hist['J'].iloc[-1]:.1f}")
print(f"CCI: {hist['CCI'].iloc[-1]:.1f}")

# 找极值
print(f"\n【极值反转参考】")

# RSI极值
min_rsi6 = hist['RSI6'].min()
min_rsi6_idx = hist['RSI6'].idxmin()
print(f"RSI6最低: {min_rsi6:.1f} ({min_rsi6_idx.strftime('%Y-%m-%d')})")

# MACD极值
min_macd_hist = hist['MACD_Hist'].min()
min_macd_idx = hist['MACD_Hist'].idxmin()
print(f"MACD柱最低: {min_macd_hist:.3f} ({min_macd_idx.strftime('%Y-%m-%d')})")

max_macd_hist = hist['MACD_Hist'].max()
max_macd_idx = hist['MACD_Hist'].idxmax()
print(f"MACD柱最高: {max_macd_hist:.3f} ({max_macd_idx.strftime('%Y-%m-%d')})")

# KDJ极值
min_j = hist['J'].min()
min_j_idx = hist['J'].idxmin()
print(f"J值最低: {min_j:.1f} ({min_j_idx.strftime('%Y-%m-%d')})")

max_j = hist['J'].max()
max_j_idx = hist['J'].idxmax()
print(f"J值最高: {max_j:.1f} ({max_j_idx.strftime('%Y-%m-%d')})")

# CCI极值
min_cci = hist['CCI'].min()
min_cci_idx = hist['CCI'].idxmin()
print(f"CCI最低: {min_cci:.1f} ({min_cci_idx.strftime('%Y-%m-%d')})")

max_cci = hist['CCI'].max()
max_cci_idx = hist['CCI'].idxmax()
print(f"CCI最高: {max_cci:.1f} ({max_cci_idx.strftime('%Y-%m-%d')})")

print("\n" + "=" * 70)
