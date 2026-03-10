import yfinance as yf
import pandas as pd

# 英特尔 INTC
ticker = yf.Ticker('INTC')

# 获取数据
hist = ticker.history(period="1y")
info = ticker.info

print("=" * 60)
print("英特尔 (INTC) 完整技术分析")
print("=" * 60)

# 基础数据
current_price = info.get('currentPrice', 0) or hist['Close'].iloc[-1]
high_52w = info.get('fiftyTwoWeekHigh', 0) or hist['Close'].max()
low_52w = info.get('fiftyTwoWeekLow', 0) or hist['Close'].min()
prev_close = info.get('previousClose', 0) or hist['Close'].iloc[-2]

print(f"\n【基础数据】")
print(f"当前价格: ${current_price:.2f}")
print(f"昨日收盘: ${prev_close:.2f}")
if prev_close:
    change = current_price - prev_close
    change_pct = (change / prev_close * 100)
    print(f"今日涨跌: ${change:.2f} ({change_pct:.2f}%)")
print(f"52周最高: ${high_52w:.2f}")
print(f"52周最低: ${low_52w:.2f}")
print(f"市值: ${info.get('marketCap', 0)/1e9:.1f}B" if info.get('marketCap') else "市值: N/A")

# 斐波那契回撤位
print(f"\n【斐波那契回撤位】（基于 ${low_52w:.2f} → ${high_52w:.2f}）")
print("-" * 40)

fib_levels = {
    '0% (高点)': high_52w,
    '23.6%': high_52w - (high_52w - low_52w) * 0.236,
    '38.2%': high_52w - (high_52w - low_52w) * 0.382,
    '50%': high_52w - (high_52w - low_52w) * 0.5,
    '61.8%': high_52w - (high_52w - low_52w) * 0.618,
    '78.6%': high_52w - (high_52w - low_52w) * 0.786,
    '100% (低点)': low_52w
}

current_zone = ""
for level, price in fib_levels.items():
    status = ""
    if abs(current_price - price) < 1:
        status = " [★] 当前位置"
        current_zone = level
    print(f"{level:15} : ${price:.2f} {status}")

print(f"\n当前价格 ${current_price:.2f} 处于: {current_zone if current_zone else '区间内'}")

if high_52w > low_52w:
    retrace_pct = (high_52w - current_price) / (high_52w - low_52w) * 100
    print(f"从52周高点回撤: ${high_52w - current_price:.2f} ({(high_52w - current_price)/high_52w*100:.1f}%)")
    print(f"已回吐涨幅比例: {retrace_pct:.1f}%")

# 计算移动平均线
print(f"\n【移动平均线】")
hist_3m = ticker.history(period="3mo")
hist_6m = ticker.history(period="6mo")

ma5 = hist['Close'].rolling(window=5).mean().iloc[-1] if len(hist) >= 5 else 0
ma10 = hist['Close'].rolling(window=10).mean().iloc[-1] if len(hist) >= 10 else 0
ma20 = hist['Close'].rolling(window=20).mean().iloc[-1] if len(hist) >= 20 else 0
ma60 = hist_3m['Close'].rolling(window=60).mean().iloc[-1] if len(hist_3m) >= 60 else 0
ma120 = hist_6m['Close'].rolling(window=120).mean().iloc[-1] if len(hist_6m) >= 120 else 0

mas = {'MA5': ma5, 'MA10': ma10, 'MA20': ma20, 'MA60': ma60, 'MA120': ma120}
for name, value in mas.items():
    if value > 0:
        diff = ((current_price - value) / value * 100)
        status = "上方" if current_price > value else "下方"
        print(f"{name:8} : ${value:.2f} (股价在{status}, 差{abs(diff):.1f}%)")

# 均线排列
print(f"\n【均线排列状态】")
if ma5 > ma10 > ma20 > ma60 > ma120:
    print("[OK] 多头排列 (强)")
elif ma5 < ma10 < ma20 < ma60 < ma120:
    print("[X] 空头排列 (弱)")
elif ma5 < ma20 and ma20 > ma60:
    print("[!] 短期转弱，中期仍强 (调整中)")
elif ma5 > ma20 and ma20 < ma60:
    print("[+] 短期转强，中期仍弱 (反弹中)")
else:
    print("[-] 均线粘合/震荡")

# 最近走势
print(f"\n【最近10日走势】")
recent = hist.tail(10)[['Open', 'High', 'Low', 'Close', 'Volume']]
print(recent)

print("\n" + "=" * 60)
