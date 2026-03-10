import yfinance as yf

# 获取甲骨文数据
ticker = yf.Ticker('ORCL')
info = ticker.info

print("=" * 50)
print("甲骨文 (Oracle / ORCL) 实时数据")
print("=" * 50)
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
print(f"历史最高: {info.get('maxAge', 'N/A')}")
print(f"市值: {info.get('marketCap', 'N/A')}")
print(f"市盈率(TTM): {info.get('trailingPE', 'N/A')}")
print(f"市净率: {info.get('priceToBook', 'N/A')}")
print(f"股息率: {info.get('dividendYield', 'N/A')}")
print("=" * 50)

# 获取历史数据
print("\n最近10日行情:")
hist = ticker.history(period="1mo")
print(hist.tail(10))

# 计算均线
print("\n移动平均线:")
if len(hist) >= 5:
    ma5 = hist['Close'].rolling(window=5).mean().iloc[-1]
    print(f"MA5: {ma5:.2f}")
if len(hist) >= 10:
    ma10 = hist['Close'].rolling(window=10).mean().iloc[-1]
    print(f"MA10: {ma10:.2f}")
if len(hist) >= 20:
    ma20 = hist['Close'].rolling(window=20).mean().iloc[-1]
    print(f"MA20: {ma20:.2f}")
if len(hist) >= 60:
    hist_60 = ticker.history(period="3mo")
    ma60 = hist_60['Close'].rolling(window=60).mean().iloc[-1]
    print(f"MA60: {ma60:.2f}")

# 获取更长期历史用于计算斐波那契
print("\n获取1年历史数据用于技术分析...")
hist_1y = ticker.history(period="1y")
if len(hist_1y) > 0:
    high_1y = hist_1y['High'].max()
    low_1y = hist_1y['Low'].min()
    current = info.get('currentPrice', 0)
    print(f"\n1年最高: {high_1y:.2f}")
    print(f"1年最低: {low_1y:.2f}")
    print(f"当前价格: {current}")
    if current and high_1y and low_1y:
        print(f"\n斐波那契回撤位 (基于 {high_1y:.2f} -> {low_1y:.2f}):")
        diff = high_1y - low_1y
        print(f"  0% (高点): {high_1y:.2f}")
        print(f"  23.6%: {low_1y + diff * 0.764:.2f}")
        print(f"  38.2%: {low_1y + diff * 0.618:.2f}")
        print(f"  50%: {low_1y + diff * 0.5:.2f}")
        print(f"  61.8%: {low_1y + diff * 0.382:.2f}")
        print(f"  78.6%: {low_1y + diff * 0.214:.2f}")
        print(f"  100% (低点): {low_1y:.2f}")
        
        # 计算当前所处位置
        current_retrace = (high_1y - current) / diff * 100
        print(f"\n当前已回撤: {current_retrace:.1f}%")
