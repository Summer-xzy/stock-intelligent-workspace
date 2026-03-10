import yfinance as yf

# 获取阿里巴巴港股数据
ticker = yf.Ticker('9988.HK')
info = ticker.info

print("=" * 40)
print("阿里巴巴-W (9988.HK) 实时数据")
print("=" * 40)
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
print("=" * 40)

# 获取历史数据
print("\n最近5日行情:")
hist = ticker.history(period="5d")
print(hist)

# 获取均线数据
print("\n移动平均线:")
hist_20 = ticker.history(period="1mo")
if len(hist_20) >= 20:
    ma20 = hist_20['Close'].rolling(window=20).mean().iloc[-1]
    print(f"MA20: {ma20:.2f}")
if len(hist_20) >= 60:
    hist_60 = ticker.history(period="3mo")
    ma60 = hist_60['Close'].rolling(window=60).mean().iloc[-1]
    print(f"MA60: {ma60:.2f}")
