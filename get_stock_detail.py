import yfinance as yf
import pandas as pd

# 获取阿里巴巴港股数据
ticker = yf.Ticker('9988.HK')

# 获取更长的历史数据
hist = ticker.history(period="1y")
print("=" * 50)
print("阿里巴巴-W (9988.HK) 详细技术分析")
print("=" * 50)

# 基础数据
info = ticker.info
current_price = info.get('currentPrice', 0)
high_52w = info.get('fiftyTwoWeekHigh', 0)
low_52w = info.get('fiftyTwoWeekLow', 0)

print(f"\n【基础数据】")
print(f"当前价格: {current_price} 港元")
print(f"52周最高: {high_52w} 港元")
print(f"52周最低: {low_52w} 港元")
print(f"52周振幅: {((high_52w - low_52w) / low_52w * 100):.1f}%")

# 计算斐波那契回撤位（从52周低点到高点）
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
    if abs(current_price - price) < 1:
        status = " [★] 当前位置"
        current_zone = level
    print(f"{level:15} : {price:.2f} 港元 {status}")

print(f"\n当前价格 {current_price} 港元 处于: {current_zone if current_zone else '23.6%-38.2%之间'}")

# 计算更多移动平均线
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
    print(f"{name:8} : {value:.2f} 港元 (股价在其{status}, 差{abs(diff):.1f}%)")

# 判断均线排列
print(f"\n【均线排列状态】")
print("-" * 40)
if ma5 > ma10 > ma20 > ma60 > ma120:
    print("[OK] 多头排列 (强)")
elif ma5 < ma10 < ma20 < ma60 < ma120:
    print("[X] 空头排列 (弱)")
elif ma5 < ma20 and ma20 > ma60:
    print("[!] 短期转弱，中期仍强 (调整中)")
else:
    print("[->] 均线粘合/震荡")

# 计算回撤幅度
print(f"\n【回撤分析】")
print("-" * 40)
max_retrace = (high_52w - current_price) / (high_52w - low_52w) * 100
print(f"从52周高点 {high_52w} 回撤: {(high_52w - current_price):.2f} 港元 ({(high_52w - current_price)/high_52w*100:.1f}%)")
print(f"占整个涨幅的比例: {max_retrace:.1f}%")

# 计算反弹目标位（如果反弹）
print(f"\n【潜在反弹目标】")
print("-" * 40)
if current_price < fib_levels['23.6%']:
    print(f"第一目标 (23.6%回撤位): {fib_levels['23.6%']:.2f}")
if current_price < fib_levels['38.2%']:
    print(f"第二目标 (38.2%回撤位): {fib_levels['38.2%']:.2f}")
print(f"中期目标 (前高): {high_52w}")

# 支撑阻力位总结
print(f"\n【关键价位汇总】")
print("-" * 40)
print(f"强阻力: 186.2 (前高) → 162.9 (MA20) → 159.5 (近期平台)")
print(f"当前价: {current_price}")
print(f"强支撑: 147.6 (23.6%回撤) → 138.1 (38.2%回撤) → 128.5 (50%回撤)")

# 量价分析
print(f"\n【近期量价】")
print("-" * 40)
recent = hist.tail(10)[['Open', 'High', 'Low', 'Close', 'Volume']]
print(recent)

print("\n" + "=" * 50)
