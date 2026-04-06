#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
从富途OpenD获取指定自选股分组的所有股票信息
用法: python3 futu_get_group.py [分组名]
示例: python3 futu_get_group.py 全部
      python3 futu_get_group.py 超级成长股
      python3 futu_get_group.py              # 默认"全部"
"""

import sys
import json
from futu import OpenQuoteContext, UserSecurityGroupType, RET_OK


def get_group_stocks(group_name: str, host: str = '127.0.0.1', port: int = 11111):
    """获取指定分组的所有股票"""
    quote_ctx = OpenQuoteContext(host=host, port=port)

    ret, groups = quote_ctx.get_user_security_group(group_type=UserSecurityGroupType.ALL)
    if ret != RET_OK:
        quote_ctx.close()
        return None, f"获取分组列表失败: {groups}"

    if group_name not in groups['group_name'].values:
        available = groups['group_name'].tolist()
        quote_ctx.close()
        return None, f"分组 '{group_name}' 不存在\n可用分组: {available}"

    ret, data = quote_ctx.get_user_security(group_name)
    quote_ctx.close()

    if ret != RET_OK:
        return None, f"获取分组失败: {data}"

    return data, None


def main():
    group_name = sys.argv[1] if len(sys.argv) > 1 else '全部'

    data, err = get_group_stocks(group_name)
    if err:
        print(f"❌ {err}")
        sys.exit(1)

    # 只保留股票和ETF，过滤掉期货/期权/指数/外汇
    filtered = data[
        data['stock_type'].isin(['STOCK', 'ETF'])
    ][['code', 'name', 'stock_type', 'lot_size']].reset_index(drop=True)

    print(f"📋 分组「{group_name}」共 {len(data)} 条，其中股票/ETF {len(filtered)} 条")
    print("=" * 70)

    for _, row in filtered.iterrows():
        code = row['code']
        code_parts = code.split('.')
        market = code_parts[0] if len(code_parts) > 1 else '??'
        market_label = {'US': '🇺🇸', 'HK': '🇭🇰', 'SH': '🇨🇳沪', 'SZ': '🇨🇳深'}.get(market, '  ')
        print(f"  {market_label} {code:15s} {row['name']}")

    # 保存JSON
    output_file = f"futu_{group_name}.json"
    result = []
    for _, row in filtered.iterrows():
        result.append({
            'code': row['code'],
            'name': row['name'],
            'type': row['stock_type'],
            'lot_size': int(row['lot_size']),
        })

    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    print(f"\n💾 已保存到 {output_file}")

    # 纯代码列表（方便配合 us_stock_analyzer_pro.py --rank 使用）
    codes_file = f"futu_{group_name}_codes.txt"
    with open(codes_file, 'w', encoding='utf-8') as f:
        for item in result:
            f.write(f"{item['code']}\n")
    print(f"📝 纯代码列表: {codes_file}")


if __name__ == '__main__':
    main()
