import yfinance as yf
import pandas as pd

# 获取阿里巴巴港股数据
ticker = yf.Ticker('9988.HK')

# 获取一年的完整历史数据
hist = ticker.history(period="1y")

print("=" * 60)
print("阿里巴巴-W (9988.HK) 52周高低点详细查询")
print("=" * 60)

# 找到最高点和最低点及对应日期
max_price = hist['Close'].max()
min_price = hist['Close'].min()
max_date = hist['Close'].idxmax()
min_date = hist['Close'].idxmin()

print(f"\n【52周最高点】")
print(f"价格: {max_price:.2f} 港元")
print(f"日期: {max_date.strftime('%Y-%m-%d')} ({max_date.strftime('%A')})")

print(f"\n【52周最低点】")
print(f"价格: {min_price:.2f} 港元")
print(f"日期: {min_date.strftime('%Y-%m-%d')} ({min_date.strftime('%A')})")

# 看看info里的数据是否一致
info = ticker.info
print(f"\n【API返回的52周数据】")
print(f"fiftyTwoWeekHigh: {info.get('fiftyTwoWeekHigh')}")
print(f"fiftyTwoWeekLow: {info.get('fiftyTwoWeekLow')}")

# 找到最低点附近的价格走势
print(f"\n【最低点前后5个交易日的走势】")
min_idx = hist.index.get_loc(min_date)
start_idx = max(0, min_idx - 5)
end_idx = min(len(hist), min_idx + 6)
around_low = hist.iloc[start_idx:end_idx][['Open', 'High', 'Low', 'Close', 'Volume']]
print(around_low)

# 找到最高点附近的价格走势
print(f"\n【最高点前后5个交易日的走势】")
max_idx = hist.index.get_loc(max_date)
start_idx = max(0, max_idx - 5)
end_idx = min(len(hist), max_idx + 6)
around_high = hist.iloc[start_idx:end_idx][['Open', 'High', 'Low', 'Close', 'Volume']]
print(around_high)

# 查看最近60天的最低点和日期
print(f"\n【最近60天最低点】")
recent_60d = hist.tail(60)
recent_min = recent_60d['Close'].min()
recent_min_date = recent_60d['Close'].idxmin()
print(f"价格: {recent_min:.2f} 港元")
print(f"日期: {recent_min_date.strftime('%Y-%m-%d')}")

print("\n" + "=" * 60)
