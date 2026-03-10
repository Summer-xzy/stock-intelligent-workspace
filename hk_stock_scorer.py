import yfinance as yf
import pandas as pd
import numpy as np

def analyze_stock_score(ticker_symbol, name):
    """计算快速决策清单评分 (0-9分)"""
    try:
        ticker = yf.Ticker(ticker_symbol)
        hist = ticker.history(period="3mo")
        info = ticker.info
        
        if len(hist) < 20:
            return None
        
        current_price = hist['Close'].iloc[-1]
        prev_close = hist['Close'].iloc[-2]
        
        # 计算均线
        ma5 = hist['Close'].rolling(window=5).mean().iloc[-1]
        ma10 = hist['Close'].rolling(window=10).mean().iloc[-1]
        ma20 = hist['Close'].rolling(window=20).mean().iloc[-1]
        ma60 = hist['Close'].rolling(window=60).mean().iloc[-1] if len(hist) >= 60 else ma20
        
        # 计算MACD
        ema12 = hist['Close'].ewm(span=12).mean()
        ema26 = hist['Close'].ewm(span=26).mean()
        dif = ema12 - ema26
        dea = dif.ewm(span=9).mean()
        macd = dif - dea
        macd_red = macd.iloc[-1] > 0
        
        # 计算RSI
        delta = hist['Close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        rsi_value = rsi.iloc[-1]
        
        # 计算成交量趋势
        vol_avg = hist['Volume'].rolling(window=10).mean()
        vol_recent = hist['Volume'].tail(5).mean()
        vol_increase = vol_recent > vol_avg.iloc[-1]
        
        # 52周高低点
        high_52w = hist['Close'].max()
        low_52w = hist['Close'].min()
        
        # 斐波那契回撤位
        fib_382 = high_52w - (high_52w - low_52w) * 0.382
        fib_618 = high_52w - (high_52w - low_52w) * 0.618
        in_fib_zone = fib_618 <= current_price <= fib_382
        above_618 = current_price > fib_618
        
        # 评分 (9项)
        score = 0
        details = []
        
        # 1. 均线多头排列
        if ma5 > ma10 > ma20 > ma60:
            score += 1
            details.append("多头排列[OK]")
        else:
            details.append("多头排列[X]")
        
        # 2. 价格>MA20
        if current_price > ma20:
            score += 1
            details.append(">MA20[OK]")
        else:
            details.append(">MA20[X]")
        
        # 3. MACD红柱
        if macd_red:
            score += 1
            details.append("MACD红柱[OK]")
        else:
            details.append("MACD红柱[X]")
        
        # 4. RSI>50
        if rsi_value > 50:
            score += 1
            details.append(f"RSI>{rsi_value:.0f}[OK]")
        else:
            details.append(f"RSI>{rsi_value:.0f}[X]")
        
        # 5. 量能配合
        if vol_increase:
            score += 1
            details.append("放量[OK]")
        else:
            details.append("放量[X]")
        
        # 6. 处于关键支撑 (简化判断: 在MA20附近5%内)
        near_support = abs(current_price - ma20) / ma20 < 0.05 or current_price > ma60
        if near_support:
            score += 1
            details.append("关键支撑[OK]")
        else:
            details.append("关键支撑[X]")
        
        # 7. 底部形态 (简化: 近5天低点逐步抬高)
        recent_lows = hist['Low'].tail(5)
        higher_lows = all(recent_lows.iloc[i] <= recent_lows.iloc[i+1] for i in range(len(recent_lows)-1))
        if higher_lows:
            score += 1
            details.append("底部形态[OK]")
        else:
            details.append("底部形态[X]")
        
        # 8. 在38.2%-61.8%区间内
        if in_fib_zone:
            score += 1
            details.append("38.2-61.8%区间[OK]")
        else:
            details.append("38.2-61.8%区间[X]")
        
        # 9. 未破61.8%
        if above_618:
            score += 1
            details.append("未破61.8%[OK]")
        else:
            details.append("未破61.8%[X]")
        
        # 计算涨跌幅
        change_pct = ((current_price - prev_close) / prev_close) * 100
        
        return {
            'name': name,
            'ticker': ticker_symbol,
            'price': current_price,
            'change_pct': change_pct,
            'score': score,
            'ma5': ma5, 'ma10': ma10, 'ma20': ma20, 'ma60': ma60,
            'rsi': rsi_value,
            'fib_382': fib_382, 'fib_618': fib_618,
            'details': details
        }
    except Exception as e:
        return {'name': name, 'ticker': ticker_symbol, 'error': str(e)}

# 港股列表
hk_stocks = [
    ('9988.HK', '阿里巴巴-W'),
    ('03690.HK', '美团-W'),
    ('00700.HK', '腾讯控股'),
    ('01810.HK', '小米集团-W'),
    ('01299.HK', '友邦保险'),
    ('02318.HK', '中国平安'),
    ('09999.HK', '网易-S'),
    ('09618.HK', '京东集团-SW'),
    ('01024.HK', '快手-W'),
    ('02015.HK', '理想汽车-W'),
    ('09888.HK', '百度集团-SW'),
    ('06060.HK', '众安在线'),
    ('01109.HK', '华润置地'),
    ('02382.HK', '舜宇光学科技'),
    ('00285.HK', '比亚迪电子'),
    ('01918.HK', '融创中国'),
    ('06886.HK', '诺亚控股'),
    ('09626.HK', '哔哩哔哩-W'),
    ('02269.HK', '药明生物'),
    ('01211.HK', '比亚迪股份'),
]

print("=" * 80)
print("港股快速决策清单评分系统 (评分≥7分筛选)")
print("=" * 80)

results = []
for ticker, name in hk_stocks:
    result = analyze_stock_score(ticker, name)
    if result and 'error' not in result:
        results.append(result)
        print(f"\n分析: {name} ({ticker})")
        print(f"  价格: {result['price']:.2f} (涨跌: {result['change_pct']:.2f}%)")
        print(f"  评分: {result['score']}/9")
        print(f"  详情: {' | '.join(result['details'])}")
    else:
        print(f"\n分析: {name} ({ticker}) - 数据获取失败")

print("\n" + "=" * 80)
print("【评分≥7分的股票】")
print("=" * 80)

high_scores = [r for r in results if r['score'] >= 7]
if high_scores:
    for r in sorted(high_scores, key=lambda x: x['score'], reverse=True):
        print(f"\n{r['name']} ({r['ticker']})")
        print(f"  评分: {r['score']}/9 [强烈推荐]")
        print(f"  当前价: {r['price']:.2f}")
        print(f"  今日涨跌: {r['change_pct']:.2f}%")
        print(f"  MA5: {r['ma5']:.2f} | MA10: {r['ma10']:.2f} | MA20: {r['ma20']:.2f}")
        print(f"  RSI: {r['rsi']:.1f}")
        print(f"  38.2%回撤: {r['fib_382']:.2f} | 61.8%回撤: {r['fib_618']:.2f}")
        ok_details = [d for d in r['details'] if '[OK]' in d]
        print(f"  满足条件: {', '.join(ok_details)}")
else:
    print("\n暂无评分≥7分的股票")

print("\n" + "=" * 80)
print("【所有股票评分汇总】")
print("=" * 80)
for r in sorted(results, key=lambda x: x['score'], reverse=True):
    star_count = r['score'] // 2
    stars = "*" * star_count
    print(f"{r['score']}/9 {stars:<5} {r['name']:<15} ({r['ticker']}) 价格:{r['price']:.2f}")

print("\n" + "=" * 80)
