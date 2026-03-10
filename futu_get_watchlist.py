"""
富途OpenD获取自选股列表
需要先启动OpenD (默认端口11111)
"""

from futu import *
import sys

def get_watchlist_groups():
    """获取自选股分组列表"""
    quote_ctx = OpenQuoteContext(host='127.0.0.1', port=11111)
    
    try:
        # 获取自选股分组
        ret, data = quote_ctx.get_user_security_group(security_firm=SecurityFirm.FUTUSECURITIES)
        
        if ret == RET_OK:
            print("=" * 60)
            print("自选股分组列表")
            print("=" * 60)
            print(data)
            return data
        else:
            print(f"获取分组失败: {data}")
            return None
    except Exception as e:
        print(f"错误: {e}")
        return None
    finally:
        quote_ctx.close()

def get_watchlist_by_group(group_name="全部"):
    """获取指定分组的自选股列表"""
    
    # 连接到OpenD (默认端口11111)
    quote_ctx = OpenQuoteContext(host='127.0.0.1', port=11111)
    
    try:
        # 获取自选股列表 - 需要指定分组名称
        ret, data = quote_ctx.get_user_security(group_name=group_name)
        
        if ret == RET_OK:
            print("=" * 60)
            print(f"富途自选股列表 [{group_name}]")
            print("=" * 60)
            print(f"\n共 {len(data)} 只自选股:\n")
            
            for idx, row in data.iterrows():
                code = row.get('code', '')
                name = row.get('name', '')
                market = row.get('market', '')
                print(f"{idx+1:3d}. {code:12s} {name:20s} ({market})")
            
            print("\n" + "=" * 60)
            
            # 保存到文件
            output_file = "futu_watchlist.txt"
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(f"富途自选股列表 [{group_name}]\n")
                f.write("=" * 60 + "\n\n")
                for idx, row in data.iterrows():
                    code = row.get('code', '')
                    name = row.get('name', '')
                    f.write(f"{code}\t{name}\n")
            
            print(f"\n已保存到文件: {output_file}")
            
            # 生成Yahoo Finance格式的代码列表
            print("\n【Yahoo Finance格式代码列表】")
            print("-" * 60)
            yahoo_codes = []
            for idx, row in data.iterrows():
                code = row.get('code', '')
                market = row.get('market', '')
                
                # 转换为Yahoo Finance格式
                if market == 'SH':
                    yahoo_code = code.replace('SH.', '') + '.SS'
                elif market == 'SZ':
                    yahoo_code = code.replace('SZ.', '') + '.SZ'
                elif market == 'HK':
                    yahoo_code = code.replace('HK.', '') + '.HK'
                elif market == 'US':
                    yahoo_code = code.replace('US.', '')
                else:
                    yahoo_code = code
                
                yahoo_codes.append((code, yahoo_code, name))
                print(f"{code:15s} -> {yahoo_code:15s} {name}")
            
            # 保存Yahoo格式
            yahoo_file = "yahoo_watchlist.txt"
            with open(yahoo_file, 'w', encoding='utf-8') as f:
                f.write("# 富途自选股 - Yahoo Finance格式\n")
                f.write("# 格式: 富途代码 -> Yahoo代码 名称\n\n")
                for futu_code, yahoo_code, name in yahoo_codes:
                    f.write(f"{yahoo_code}\n")
            
            # 保存映射表
            map_file = "stock_mapping.txt"
            with open(map_file, 'w', encoding='utf-8') as f:
                f.write("富途代码\tYahoo代码\t名称\n")
                f.write("=" * 60 + "\n")
                for futu_code, yahoo_code, name in yahoo_codes:
                    f.write(f"{futu_code}\t{yahoo_code}\t{name}\n")
            
            print(f"\nYahoo格式已保存到: {yahoo_file}")
            print(f"代码映射表已保存到: {map_file}")
            
            return data
            
        else:
            print(f"获取失败: {data}")
            print("\n可用的分组名称:")
            groups = get_watchlist_groups()
            if groups is not None:
                print(groups)
            return None
            
    except Exception as e:
        print(f"错误: {e}")
        print("\n请确认:")
        print("1. OpenD已启动 (./OpenD)")
        print("2. 端口11111未被占用")
        print("3. 已登录富途账号")
        return None
        
    finally:
        quote_ctx.close()

if __name__ == "__main__":
    print("正在连接OpenD获取自选股...")
    print("(请确保OpenD已启动并登录)\n")
    
    # 先尝试获取默认分组
    df = get_watchlist_by_group("全部")
    
    if df is None:
        # 如果失败，尝试其他常见分组名
        print("\n尝试其他分组名称...")
        for group in ["自选股", "港股", "美股", "A股", "My Stock"]:
            print(f"\n尝试分组: {group}")
            df = get_watchlist_by_group(group)
            if df is not None:
                break
    
    if df is not None and len(df) > 0:
        print("\n" + "=" * 60)
        print("获取成功！")
        print("=" * 60)
        print("\n生成文件:")
        print("1. futu_watchlist.txt - 富途格式")
        print("2. yahoo_watchlist.txt - Yahoo Finance格式")
        print("3. stock_mapping.txt - 代码映射表")
        sys.exit(0)
    else:
        print("\n获取失败，请检查:")
        print("1. OpenD是否已启动")
        print("2. 是否已登录富途账号")
        print("3. 自选股分组名称是否正确")
        sys.exit(1)
