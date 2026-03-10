import yfinance as yf
import pandas as pd
import time

# 读取自选股列表
with open(r'C:\Users\52616\.openclaw\media\inbound\yahoo_watchlist---21af0aec-f7e0-4760-861f-6a0939703f25', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# 解析股票代码
stocks = []
for line in lines:
    line = line.strip()
    if not line or line.startswith('#'):
        continue
    
    # 转换格式
    if line.startswith('SZ.'):
        code = line.replace('SZ.', '') + '.SZ'
        name = line
    elif line.startswith('SH.'):
        code = line.replace('SH.', '') + '.SS'
        name = line
    elif line.startswith('HK.'):
        code = line.replace('HK.', '') + '.HK'
        name = line
    elif line.startswith('US.'):
        code = line.replace('US.', '')
        name = line
    elif line.startswith('FX.'):
        continue  # 跳过外汇
    elif line.startswith('JP.'):
        continue  # 跳过日本
    elif line.startswith('SG.'):
        continue  # 跳过新加坡
    elif 'main' in line.lower():
        continue  # 跳过期货
    else:
        code = line
        name = line
    
    # 跳过指数
    if code in ['SPY', 'QQQ', 'DIA', 'IXIC', 'SPX', 'VIX', 'HSImain', 'VIX']:
        continue
    
    stocks.append((code, name))

print(f"共 {len(stocks)} 只自选股需要分析")
print("=" * 80)

def analyze_stock(code, name):
    """快速分析股票"""
    try:
        ticker = yf.Ticker(code)
        hist = ticker.history(period="3mo")
        
        if len(hist) < 20:
            return None
        
        current_price = hist['Close'].iloc[-1]
        high_52w = hist['Close'].max()
        low_52w = hist['Close'].min()
        
        # 计算均线
        ma5 = hist['Close'].rolling(window=5).mean().iloc[-1]
        ma20 = hist['Close'].rolling(window=20).mean().iloc[-1]
        ma60 = hist['Close'].rolling(window=60).mean().iloc[-1] if len(hist) >= 60 else ma20
        
        # 计算MACD
        ema12 = hist['Close'].ewm(span=12).mean()
        ema26 = hist['Close'].ewm(span=26).mean()
        macd = (ema12 - ema26).iloc[-1]
        
        # 计算RSI
        delta = hist['Close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        rsi = (100 - (100 / (1 + rs))).iloc[-1]
        
        # 斐波那契回撤位
        fib_382 = high_52w - (high_52w - low_52w) * 0.382
        fib_618 = high_52w - (high_52w - low_52w) * 0.618
        in_fib_zone = fib_618 <= current_price <= fib_382
        above_618 = current_price > fib_618
        
        # 评分 (简化版6项)
        score = 0
        if current_price > ma5: score += 1
        if current_price > ma20: score += 1
        if macd > 0: score += 1
        if rsi > 50: score += 1
        if in_fib_zone or current_price > fib_382: score += 1
        if above_618: score += 1
        
        # 趋势判断
        trend = "Unknown"
        if ma5 > ma20 > ma60:
            trend = "Strong Up"
        elif ma5 < ma20 < ma60:
            trend = "Strong Down"
        elif current_price > ma20:
            trend = "Up"
        else:
            trend = "Down"
        
        return {
            'code': code,
            'name': name,
            'price': current_price,
            'score': score,
            'trend': trend,
            'rsi': rsi,
            'ma5': ma5,
            'ma20': ma20,
            'fib_382': fib_382,
            'fib_618': fib_618
        }
    except Exception as e:
        return {'code': code, 'name': name, 'error': str(e)}

# 批量分析
results = []
for i, (code, name) in enumerate(stocks[:30]):  # 先分析前30只
    print(f"分析 {i+1}/30: {code}...", end=' ')
    result = analyze_stock(code, name)
    if result:
        if 'error' in result:
            print(f"失败: {result['error'][:30]}")
        else:
            print(f"完成 (评分: {result['score']}/6)")
            results.append(result)
    time.sleep(0.5)  # 避免请求过快

# 输出结果
print("\n" + "=" * 80)
print("【评分≥5分的优质股票】")
print("=" * 80)

high_scores = [r for r in results if r.get('score', 0) >= 5]
if high_scores:
    for r in sorted(high_scores, key=lambda x: x['score'], reverse=True):
        print(f"\n{r['name']} ({r['code']})")
        print(f"  评分: {r['score']}/6 | 趋势: {r['trend']}")
        print(f"  价格: {r['price']:.2f} | RSI: {r['rsi']:.1f}")
        print(f"  MA20: {r['ma20']:.2f} | 38.2%回撤: {r['fib_382']:.2f}")
else:
    print("暂无评分≥5分的股票")

print("\n" + "=" * 80)
print("【所有股票评分汇总】")
print("=" * 80)
for r in sorted(results, key=lambda x: x.get('score', 0), reverse=True):
    if 'error' not in r:
        stars = "*" * r['score']
        print(f"{r['score']}/6 {stars:<6} {r['name']:<20} ({r['code']}) 价格:{r['price']:.2f} 趋势:{r['trend']}")

print("\n" + "=" * 80)
