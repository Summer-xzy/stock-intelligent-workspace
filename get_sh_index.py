import urllib.request
import json

# 腾讯财经API获取上证指数历史K线数据
# 获取近5日数据
url = 'https://web.ifzq.gtimg.cn/appstock/app/fqkline/get?param=sh000001,day,,,5,qfq'
try:
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=15) as response:
        content = response.read().decode('utf-8')
        data = json.loads(content)
        
        # 解析数据
        stock_data = data.get('data', {}).get('sh000001', {})
        day_data = stock_data.get('day', [])
        
        print("上证指数近5日走势:")
        print("-" * 50)
        for item in day_data:
            # item格式: [日期, 开盘, 收盘, 最低, 最高, 成交量]
            date = item[0]
            open_p = float(item[1])
            close_p = float(item[2])
            low_p = float(item[3])
            high_p = float(item[4])
            vol = float(item[5])
            
            # 计算涨跌幅
            # 需要前一天的收盘来计算涨跌幅
            
            print(f"{date}: 开{open_p:.2f}, 收{close_p:.2f}, 高{high_p:.2f}, 低{low_p:.2f}, 量{vol/10000:.0f}万手")
        
        # 计算昨天涨跌幅
        if len(day_data) >= 2:
            yest = day_data[-2]
            today = day_data[-1]
            yest_close = float(yest[2])
            today_close = float(today[2])
            change = today_close - yest_close
            change_pct = (change / yest_close) * 100
            
            print("-" * 50)
            print(f"昨天({yest[0]}): 收{yest_close:.2f}")
            print(f"今天({today[0]}): 收{today_close:.2f}, 涨跌{change:+.2f} ({change_pct:+.2f}%)")
            
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
