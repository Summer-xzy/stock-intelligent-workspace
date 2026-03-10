import yfinance as yf
import pandas as pd

# 获取特斯拉数据
ticker = yf.Ticker('TSLA')

# 获取一年的完整历史数据
hist = ticker.history(period="1y")
info = ticker.info

print("=" * 60)
print("特斯拉 (TSLA) 完整技术分析")
print("=" * 60)

# 基础数据
current_price = info.get('currentPrice', 0)
high_52w = info.get('fiftyTwoWeekHigh', 0)
low_52w = info.get('fiftyTwoWeekLow', 0)
prev_close = info.get('previousClose', 0)

print(f"\n【基础数据】")
print(f"当前价格: ${current_price}")
print(f"昨日收盘: ${prev_close}")
change = current_price - prev_close
change_pct = (change / prev_close * 100) if prev_close else 0
print(f"今日涨跌: ${change:.2f} ({change_pct:.2f}%)")
print(f"52周最高: ${high_52w}")
print(f"52周最低: ${low_52w}")
print(f"52周振幅: {((high_52w - low_52w) / low_52w * 100):.1f}%")
print(f"成交量: {info.get('volume', 'N/A')}")
print(f"市值: ${info.get('marketCap', 0)/1e9:.1f}B")
print(f"市盈率(TTM): {info.get('trailingPE', 'N/A')}")

# 计算斐波那契回撤位
print(f"\n【斐波那契回撤位】（基于 {low_52w} → {high_52w}）")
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
    if abs(current_price - price) < 2:
        status = " [★] 当前位置"
        current_zone = level
    print(f"{level:15} : ${price:.2f} {status}")

print(f"\n当前价格 ${current_price} 处于: {current_zone if current_zone else '区间内'}")

# 回撤分析
retrace_pct = (high_52w - current_price) / (high_52w - low_52w) * 100
print(f"从52周高点回撤: ${high_52w - current_price:.2f} ({(high_52w - current_price)/high_52w*100:.1f}%)")
print(f"已回吐涨幅比例: {retrace_pct:.1f}%")

# 计算移动平均线
print(f"\n【移动平均线】")
print("-" * 40)

hist_3m = ticker.history(period="3mo")
hist_6m = ticker.history(period="6mo")

ma5 = hist['Close'].rolling(window=5).mean().iloc[-1]
ma10 = hist['Close'].rolling(window=10).mean().iloc[-1]
ma20 = hist['Close'].rolling(window=20).mean().iloc[-1]
ma60 = hist_3m['Close'].rolling(window=60).mean().iloc[-1]
ma120 = hist_6m['Close'].rolling(window=120).mean().iloc[-1]

mas = {
    'MA5': ma5,
    'MA10': ma10,
    'MA20': ma20,
    'MA60': ma60,
    'MA120': ma120
}

for name, value in mas.items():
    diff = ((current_price - value) / value * 100)
    status = "上方" if current_price > value else "下方"
    print(f"{name:8} : ${value:.2f} (股价在{status}, 差{abs(diff):.1f}%)")

# 均线排列判断
print(f"\n【均线排列状态】")
print("-" * 40)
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

# 找到最高点和最低点日期
max_price = hist['Close'].max()
min_price = hist['Close'].min()
max_date = hist['Close'].idxmax()
min_date = hist['Close'].idxmin()

print(f"\n【52周高低点日期】")
print(f"最高点: ${max_price:.2f}  on {max_date.strftime('%Y-%m-%d')}")
print(f"最低点: ${min_price:.2f}  on {min_date.strftime('%Y-%m-%d')}")

# 最近10天走势
print(f"\n【最近10日走势】")
print("-" * 40)
recent = hist.tail(10)[['Open', 'High', 'Low', 'Close', 'Volume']]
print(recent)

print("\n" + "=" * 60)
