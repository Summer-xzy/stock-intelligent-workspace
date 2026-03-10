import yfinance as yf
import pandas as pd

# 索通发展 A股代码: 603612.SH (沪市主板)
# 也可以尝试 300056.SZ (创业板) - 需要确认

ticker = yf.Ticker('603612.SS')  # 上海交易所后缀是 .SS

# 获取数据
hist = ticker.history(period="1y")
info = ticker.info

print("=" * 60)
print("索通发展 (603612.SH) 完整技术分析")
print("=" * 60)

# 基础数据
current_price = info.get('currentPrice', 0)
high_52w = info.get('fiftyTwoWeekHigh', 0)
low_52w = info.get('fiftyTwoWeekLow', 0)
prev_close = info.get('previousClose', 0)

print(f"\n【基础数据】")
print(f"股票名称: {info.get('longName', '索通发展')}")
print(f"当前价格: {current_price} RMB")
print(f"昨日收盘: {prev_close} RMB")
if prev_close and current_price:
    change = current_price - prev_close
    change_pct = (change / prev_close * 100)
    print(f"今日涨跌: {change:.2f} ({change_pct:.2f}%)")
print(f"52周最高: {high_52w} RMB")
print(f"52周最低: {low_52w} RMB")
if high_52w and low_52w:
    print(f"52周振幅: {((high_52w - low_52w) / low_52w * 100):.1f}%")
print(f"成交量: {info.get('volume', 'N/A')}")
if info.get('marketCap'):
    print(f"市值: {info.get('marketCap', 0)/1e8:.1f}亿")

# 行业信息
print(f"行业: {info.get('industry', 'N/A')}")
print(f"板块: {info.get('sector', 'N/A')}")

# 斐波那契回撤位
if high_52w and low_52w and high_52w > low_52w:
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
        if abs(current_price - price) < (high_52w - low_52w) * 0.02:
            status = " [★] 当前位置"
            current_zone = level
        print(f"{level:15} : {price:.2f} {status}")
    
    print(f"\n当前价格 {current_price} 处于: {current_zone if current_zone else '区间内'}")
    
    retrace_pct = (high_52w - current_price) / (high_52w - low_52w) * 100
    print(f"从52周高点回撤: {high_52w - current_price:.2f} ({(high_52w - current_price)/high_52w*100:.1f}%)")
    print(f"已回吐涨幅比例: {retrace_pct:.1f}%")

# 计算移动平均线
if len(hist) > 0:
    print(f"\n【移动平均线】")
    print("-" * 40)
    
    hist_3m = ticker.history(period="3mo")
    hist_6m = ticker.history(period="6mo")
    
    ma5 = hist['Close'].rolling(window=5).mean().iloc[-1] if len(hist) >= 5 else 0
    ma10 = hist['Close'].rolling(window=10).mean().iloc[-1] if len(hist) >= 10 else 0
    ma20 = hist['Close'].rolling(window=20).mean().iloc[-1] if len(hist) >= 20 else 0
    ma60 = hist_3m['Close'].rolling(window=60).mean().iloc[-1] if len(hist_3m) >= 60 else 0
    ma120 = hist_6m['Close'].rolling(window=120).mean().iloc[-1] if len(hist_6m) >= 120 else 0
    
    mas = {'MA5': ma5, 'MA10': ma10, 'MA20': ma20, 'MA60': ma60, 'MA120': ma120}
    for name, value in mas.items():
        if value > 0 and current_price > 0:
            diff = ((current_price - value) / value * 100)
            status = "上方" if current_price > value else "下方"
            print(f"{name:8} : {value:.2f} (股价在{status}, 差{abs(diff):.1f}%)")
    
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
    max_price = hist['Close'].max()
    min_price = hist['Close'].min()
    max_date = hist['Close'].idxmax()
    min_date = hist['Close'].idxmin()
    print(f"\n【52周高低点日期】")
    print(f"最高点: {max_price:.2f} on {max_date.strftime('%Y-%m-%d')}")
    print(f"最低点: {min_price:.2f} on {min_date.strftime('%Y-%m-%d')}")
    
    # 最近10天
    print(f"\n【最近10日走势】")
    recent = hist.tail(10)[['Open', 'High', 'Low', 'Close', 'Volume']]
    print(recent)
else:
    print("\n未获取到历史数据，尝试其他代码...")
    # 尝试其他可能的后缀
    for suffix in ['.SH', '.SZ']:
        try:
            alt_ticker = yf.Ticker(f'603612{suffix}')
            alt_hist = alt_ticker.history(period="1y")
            if len(alt_hist) > 0:
                print(f"成功获取数据，后缀: {suffix}")
                break
        except:
            continue

print("\n" + "=" * 60)
