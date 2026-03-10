import yfinance as yf
import pandas as pd

# 再鼎医药港股代码: 9688.HK
# 再鼎医药美股代码: ZLAB

# 先尝试港股
ticker_hk = yf.Ticker('9688.HK')
ticker_us = yf.Ticker('ZLAB')

# 获取数据
hist_hk = ticker_hk.history(period="1y")
hist_us = ticker_us.history(period="1y")
info_hk = ticker_hk.info
info_us = ticker_us.info

print("=" * 60)
print("再鼎医药 (ZLAB / 9688.HK) 完整技术分析")
print("=" * 60)

# 美股数据
print(f"\n【美股 ZLAB 基础数据】")
current_price_us = info_us.get('currentPrice', 0)
high_52w_us = info_us.get('fiftyTwoWeekHigh', 0)
low_52w_us = info_us.get('fiftyTwoWeekLow', 0)
prev_close_us = info_us.get('previousClose', 0)

print(f"当前价格: ${current_price_us}")
print(f"昨日收盘: ${prev_close_us}")
if prev_close_us:
    change_us = current_price_us - prev_close_us
    change_pct_us = (change_us / prev_close_us * 100)
    print(f"今日涨跌: ${change_us:.2f} ({change_pct_us:.2f}%)")
print(f"52周最高: ${high_52w_us}")
print(f"52周最低: ${low_52w_us}")
print(f"市值: ${info_us.get('marketCap', 0)/1e9:.2f}B" if info_us.get('marketCap') else "市值: N/A")

# 港股数据
print(f"\n【港股 9688.HK 基础数据】")
current_price_hk = info_hk.get('currentPrice', 0)
high_52w_hk = info_hk.get('fiftyTwoWeekHigh', 0)
low_52w_hk = info_hk.get('fiftyTwoWeekLow', 0)
prev_close_hk = info_hk.get('previousClose', 0)

print(f"当前价格: HK${current_price_hk}")
print(f"昨日收盘: HK${prev_close_hk}")
if prev_close_hk:
    change_hk = current_price_hk - prev_close_hk
    change_pct_hk = (change_hk / prev_close_hk * 100)
    print(f"今日涨跌: HK${change_hk:.2f} ({change_pct_hk:.2f}%)")
print(f"52周最高: HK${high_52w_hk}")
print(f"52周最低: HK${low_52w_hk}")

# 使用美股数据做详细分析（流动性更好）
print(f"\n【详细分析基于 ZLAB (美股)】")
print("-" * 40)

# 斐波那契回撤位
print(f"\n【斐波那契回撤位】（基于 ${low_52w_us} → ${high_52w_us}）")
fib_levels = {
    '0% (高点)': high_52w_us,
    '23.6%': high_52w_us - (high_52w_us - low_52w_us) * 0.236,
    '38.2%': high_52w_us - (high_52w_us - low_52w_us) * 0.382,
    '50%': high_52w_us - (high_52w_us - low_52w_us) * 0.5,
    '61.8%': high_52w_us - (high_52w_us - low_52w_us) * 0.618,
    '78.6%': high_52w_us - (high_52w_us - low_52w_us) * 0.786,
    '100% (低点)': low_52w_us
}

current_zone = ""
for level, price in fib_levels.items():
    status = ""
    if abs(current_price_us - price) < 1:
        status = " [★] 当前位置"
        current_zone = level
    print(f"{level:15} : ${price:.2f} {status}")

print(f"\n当前价格 ${current_price_us} 处于: {current_zone if current_zone else '区间内'}")

if high_52w_us > low_52w_us:
    retrace_pct = (high_52w_us - current_price_us) / (high_52w_us - low_52w_us) * 100
    print(f"从52周高点回撤: ${high_52w_us - current_price_us:.2f} ({(high_52w_us - current_price_us)/high_52w_us*100:.1f}%)")
    print(f"已回吐涨幅比例: {retrace_pct:.1f}%")

# 计算移动平均线
print(f"\n【移动平均线】")
hist_3m = ticker_us.history(period="3mo")
hist_6m = ticker_us.history(period="6mo")

ma5 = hist_us['Close'].rolling(window=5).mean().iloc[-1] if len(hist_us) >= 5 else 0
ma10 = hist_us['Close'].rolling(window=10).mean().iloc[-1] if len(hist_us) >= 10 else 0
ma20 = hist_us['Close'].rolling(window=20).mean().iloc[-1] if len(hist_us) >= 20 else 0
ma60 = hist_3m['Close'].rolling(window=60).mean().iloc[-1] if len(hist_3m) >= 60 else 0
ma120 = hist_6m['Close'].rolling(window=120).mean().iloc[-1] if len(hist_6m) >= 120 else 0

mas = {'MA5': ma5, 'MA10': ma10, 'MA20': ma20, 'MA60': ma60, 'MA120': ma120}
for name, value in mas.items():
    if value > 0:
        diff = ((current_price_us - value) / value * 100)
        status = "上方" if current_price_us > value else "下方"
        print(f"{name:8} : ${value:.2f} (股价在{status}, 差{abs(diff):.1f}%)")

# 均线排列
print(f"\n【均线排列状态】")
if ma5 > ma10 > ma20 > ma60 > ma120:
    print("[OK] 多头排列 (强)")
elif ma5 < ma10 < ma20 < ma60 < ma120:
    print("[X] 空头排列 (弱)")
elif ma5 < ma20 and ma20 > ma60:
    print("[!] 短期转弱，中期仍强")
elif ma5 > ma20 and ma20 < ma60:
    print("[+] 短期转强，中期仍弱")
else:
    print("[-] 均线粘合/震荡")

# 高低点日期
if len(hist_us) > 0:
    max_price = hist_us['Close'].max()
    min_price = hist_us['Close'].min()
    max_date = hist_us['Close'].idxmax()
    min_date = hist_us['Close'].idxmin()
    print(f"\n【52周高低点日期】")
    print(f"最高点: ${max_price:.2f} on {max_date.strftime('%Y-%m-%d')}")
    print(f"最低点: ${min_price:.2f} on {min_date.strftime('%Y-%m-%d')}")

# 最近10天
print(f"\n【最近10日走势】")
recent = hist_us.tail(10)[['Open', 'High', 'Low', 'Close', 'Volume']]
print(recent)

print("\n" + "=" * 60)
