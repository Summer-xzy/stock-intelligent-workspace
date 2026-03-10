import pandas as pd
import os
import json
import xlrd
from xlutils.copy import copy

media_dir = r'C:\Users\52616\.openclaw\media\inbound'

# 找到台账文件
file1 = None
for f in os.listdir(media_dir):
    if '2026' in f and '福成' in f:
        file1 = os.path.join(media_dir, f)
        break

# 读取april_data.json
with open('april_data.json', 'r', encoding='utf-8') as f:
    april_data = json.load(f)

print('=== 更新台账4月表 ===')
print()

# 使用xlrd读取原始文件
rb = xlrd.open_workbook(file1, formatting_info=True)

# 复制工作簿
wb = copy(rb)

# 获取4月sheet（索引5）
ws = wb.get_sheet(5)

# 水泥42.5的数据从行3开始（Excel行4）
# 列4是完工入库数量
print('正在填写水泥42.5每日产量...')
for i, data in enumerate(april_data):
    row = 3 + i  # 从行3开始
    production = data['production']
    # 列4填入完工入库数量
    ws.write(row, 4, production)
    print(f'  行{row+1} (4月{i+1}日): {production}')

# 更新小计行（行33，即Excel行34）
subtotal = sum(d['production'] for d in april_data)
ws.write(33, 4, subtotal)
print(f'  行34 (小计): {subtotal}')

# 更新本月合计行（行70，即Excel行71）
# 本月合计 = 水泥42.5小计 + 其他产品小计
# 先只更新水泥42.5的部分
ws.write(70, 4, subtotal)
print(f'  行71 (本月合计-完工入库): {subtotal}')

# 保存修改后的文件
output_file = os.path.join(media_dir, '2026福成新厂产值产量台账_已更新4月.xls')
wb.save(output_file)
print()
print(f'台账已更新并保存到: {output_file}')
print()
print('=== 填写完成 ===')
print(f'4月水泥42.5总产量: {subtotal:.2f} 吨')
