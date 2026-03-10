import yfinance as yf
import pandas as pd

# 获取甲骨文数据
ticker = yf.Ticker('ORCL')
info = ticker.info

print("=" * 60)
print("甲骨文 (Oracle / ORCL) 完整技术分析数据")
print("=" * 60)

# 基本信息
print(f"\n【基本信息】")
print(f"名称: {info.get('longName', 'N/A')}")
print(f"当前价格: {info.get('currentPrice', 'N/A')}")
print(f"今日开盘: {info.get('open', 'N/A')}")
print(f"今日最高: {info.get('dayHigh', 'N/A')}")
print(f"今日最低: {info.get('dayLow', 'N/A')}")
print(f"昨日收盘: {info.get('previousClose', 'N/A')}")
print(f"今日涨跌: {info.get('regularMarketChange', 'N/A')}")
print(f"涨跌幅: {info.get('regularMarketChangePercent', 'N/A')}%")
print(f"成交量: {info.get('volume', 'N/A')}")
print(f"52周最高: {info.get('fiftyTwoWeekHigh', 'N/A')}")
print(f"52周最低: {info.get('fiftyTwoWeekLow', 'N/A')}")
print(f"市值: {info.get('marketCap', 'N/A')}")
print(f"市盈率(TTM): {info.get('trailingPE', 'N/A')}")

# 获取历史数据用于计算均线和斐波那契
current_price = info.get('currentPrice', 158.12)

print(f"\n【移动平均线 MA + EMA】")

# 获取不同周期的数据
hist_6m = ticker.history(period="6mo")
hist_1y = ticker.history(period="1y")

# 计算MA
if len(hist_6m) >= 20:
    ma20 = hist_6m['Close'].rolling(window=20).mean().iloc[-1]
    print(f"MA20: {ma20:.2f}")
    
if len(hist_6m) >= 60:
    ma60 = hist_6m['Close'].rolling(window=60).mean().iloc[-1]
    print(f"MA60: {ma60:.2f}")
    
if len(hist_1y) >= 120:
    ma120 = hist_1y['Close'].rolling(window=120).mean().iloc[-1]
    print(f"MA120: {ma120:.2f}")

# 计算EMA
if len(hist_6m) >= 20:
    ema20 = hist_6m['Close'].ewm(span=20, adjust=False).mean().iloc[-1]
    print(f"EMA20: {ema20:.2f}")
    
if len(hist_6m) >= 60:
    ema60 = hist_6m['Close'].ewm(span=60, adjust=False).mean().iloc[-1]
    print(f"EMA60: {ema60:.2f}")
    
if len(hist_1y) >= 120:
    ema120 = hist_1y['Close'].ewm(span=120, adjust=False).mean().iloc[-1]
    print(f"EMA120: {ema120:.2f}")

# 斐波那契回撤位（基于1年高低点）
print(f"\n【斐波那契回撤位】")
high_1y = hist_1y['High'].max()
low_1y = hist_1y['Low'].min()
print(f"1年最高: {high_1y:.2f}")
print(f"1年最低: {low_1y:.2f}")
print(f"当前价格: {current_price}")

diff = high_1y - low_1y
print(f"\n回撤位:")
print(f"  0% (高点): {high_1y:.2f}")
print(f"  23.6%: {low_1y + diff * 0.764:.2f}")
print(f"  38.2%: {low_1y + diff * 0.618:.2f}")
print(f"  50%: {low_1y + diff * 0.5:.2f}")
print(f"  61.8%: {low_1y + diff * 0.382:.2f}")
print(f"  78.6%: {low_1y + diff * 0.214:.2f}")
print(f"  100% (低点): {low_1y:.2f}")

current_retrace = (high_1y - current_price) / diff * 100
print(f"\n当前已回撤: {current_retrace:.1f}%")

# 斐波那契趋势扩展 - 上涨目标
print(f"\n【斐波那契趋势扩展 - 上涨目标】")
print("假设突破近期高点 $170:")
breakout_high = 170  # 假设突破点
wave_low = low_1y    # 波段低点
wave_diff = breakout_high - wave_low

print(f"突破点: ${breakout_high}")
print(f"波段低点: ${wave_low:.2f}")
print(f"波段幅度: ${wave_diff:.2f}")
print(f"\n上涨目标:")
print(f"  127.2%: ${breakout_high + wave_diff * 0.272:.2f}")
print(f"  161.8%: ${breakout_high + wave_diff * 0.618:.2f}")
print(f"  200%: ${breakout_high + wave_diff:.2f}")
print(f"  261.8%: ${breakout_high + wave_diff * 1.618:.2f}")

# 斐波那契趋势扩展 - 下跌目标
print(f"\n【斐波那契趋势扩展 - 下跌目标】")
print("假设跌破近期低点 $155:")
breakout_low = 155   # 假设跌破点
wave_high = high_1y  # 波段高点
wave_diff_down = wave_high - breakout_low

print(f"跌破点: ${breakout_low}")
print(f"波段高点: ${wave_high:.2f}")
print(f"波段幅度: ${wave_diff_down:.2f}")
print(f"\n下跌目标:")
print(f"  127.2%: ${breakout_low - wave_diff_down * 0.272:.2f}")
print(f"  161.8%: ${breakout_low - wave_diff_down * 0.618:.2f}")
print(f"  200%: ${breakout_low - wave_diff_down:.2f}")

print("\n" + "=" * 60)
