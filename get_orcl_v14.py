import yfinance as yf
import pandas as pd
import numpy as np

# 获取甲骨文数据
ticker = yf.Ticker('ORCL')
info = ticker.info

# 获取1年历史数据
hist = ticker.history(period="1y")
current_price = info.get('currentPrice', 158.22)

print("=" * 70)
print("甲骨文 (Oracle / ORCL) 完整技术分析 - v1.4 模板")
print("=" * 70)

# 基本信息
print(f"\n【基本信息】")
print(f"名称: {info.get('longName', 'N/A')}")
print(f"当前价格: ${current_price:.2f}")
print(f"今日涨跌: +{info.get('regularMarketChangePercent', 1.31):.2f}%")
print(f"52周最高: ${info.get('fiftyTwoWeekHigh', 345.72):.2f}")
print(f"52周最低: ${info.get('fiftyTwoWeekLow', 118.86):.2f}")
print(f"市值: ${info.get('marketCap', 454700000000)/1e9:.0f}B")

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

# 找极值反转点
print(f"\n【移动平均线】")
print(f"MA20: {hist['MA20'].iloc[-1]:.2f}")
print(f"MA60: {hist['MA60'].iloc[-1]:.2f}")
print(f"MA120: {hist['MA120'].iloc[-1]:.2f}")
print(f"EMA20: {hist['EMA20'].iloc[-1]:.2f}")
print(f"EMA60: {hist['EMA60'].iloc[-1]:.2f}")
print(f"EMA120: {hist['EMA120'].iloc[-1]:.2f}")

# 找最近的重要低点和反弹
# 52周低点在2026-02-06附近
recent_low_idx = hist['Close'].idxmin()
recent_low_price = hist['Close'].min()
recent_low_date = recent_low_idx.strftime('%Y-%m-%d')

print(f"\n【关键低点】")
print(f"52周最低点: ${recent_low_price:.2f} ({recent_low_date})")

# 找反弹时的指标值
low_idx_pos = hist.index.get_loc(recent_low_idx)
if low_idx_pos + 3 < len(hist):
    rebound_idx = low_idx_pos + 3  # 反弹3天后
    rebound_row = hist.iloc[rebound_idx]
    print(f"\n反弹3天后 ({rebound_row.name.strftime('%Y-%m-%d')}):")
    print(f"  价格: ${rebound_row['Close']:.2f} (涨幅: {(rebound_row['Close']/recent_low_price-1)*100:.1f}%)")
    print(f"  RSI6: {rebound_row['RSI6']:.1f}")
    print(f"  RSI12: {rebound_row['RSI12']:.1f}")
    print(f"  MACD柱: {rebound_row['MACD_Hist']:.3f}")
    print(f"  J值: {rebound_row['J']:.1f}")
    print(f"  CCI: {rebound_row['CCI']:.1f}")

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

# 找RSI极值
min_rsi6 = hist['RSI6'].min()
min_rsi6_idx = hist['RSI6'].idxmin()
print(f"\n【RSI极值】")
print(f"RSI6最低: {min_rsi6:.1f} ({min_rsi6_idx.strftime('%Y-%m-%d')})")

# 找MACD柱极值
min_macd_hist = hist['MACD_Hist'].min()
min_macd_idx = hist['MACD_Hist'].idxmin()
print(f"\n【MACD极值】")
print(f"MACD柱最低: {min_macd_hist:.3f} ({min_macd_idx.strftime('%Y-%m-%d')})")

# 找J值极值
min_j = hist['J'].min()
min_j_idx = hist['J'].idxmin()
print(f"\n【KDJ极值】")
print(f"J值最低: {min_j:.1f} ({min_j_idx.strftime('%Y-%m-%d')})")

# 找CCI极值
min_cci = hist['CCI'].min()
min_cci_idx = hist['CCI'].idxmin()
print(f"\n【CCI极值】")
print(f"CCI最低: {min_cci:.1f} ({min_cci_idx.strftime('%Y-%m-%d')})")

print("\n" + "=" * 70)
