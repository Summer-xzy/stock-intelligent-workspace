import pandas as pd
import os
import xlrd
from xlutils.copy import copy

media_dir = r'C:\Users\52616\.openclaw\media\inbound'

# 找到文件
file_ledger = None
file_sheet2 = None
for f in os.listdir(media_dir):
    if '2026' in f and '福成' in f and '已更新' not in f and '628f' in f:
        file_ledger = os.path.join(media_dir, f)
    elif 'Sheet2' in f and '重新计算' in f:
        file_sheet2 = os.path.join(media_dir, f)

print('台账文件:', file_ledger)
print('Sheet2文件:', file_sheet2)
print()

# 读取Sheet2的数据
df_sheet2 = pd.read_excel(file_sheet2, sheet_name='Sheet2')

# 提取PC425和PO425数据（前30天）
pc425_data = df_sheet2['PC425'].iloc[:30].tolist()
po425_data = df_sheet2['PO425'].iloc[:30].tolist()

print('PC425数据条数:', len(pc425_data))
print('PO425数据条数:', len(po425_data))
print('PC425总和:', sum(pc425_data))
print('PO425总和:', sum(po425_data))
print()

# 使用xlrd打开台账文件
rb = xlrd.open_workbook(file_ledger, formatting_info=True)
wb = copy(rb)

# 获取4月sheet（索引5）
ws = wb.get_sheet(5)

print('=== 填写数据到账台4月表 ===')
print()

# 填写PO425到水泥42.5（行3-32，列4）
# xlwt的行和列索引从0开始
print('填写PO425到水泥42.5（Excel行4-33）...')
for i, value in enumerate(po425_data):
    row = 3 + i  # 行3对应Excel第4行（水泥42.5第1天）
    ws.write(row, 4, value)  # 列4是第5列（完工入库数量）
    if i < 3 or i >= 27:
        print('  Excel行' + str(row+1) + ' (4月' + str(i+1) + '日): ' + str(value))

# 填写PC425到新PO42.5（行34-63，列4）
print()
print('填写PC425到新PO42.5（Excel行35-64）...')
for i, value in enumerate(pc425_data):
    row = 34 + i  # 行34对应Excel第35行（新PO42.5第1天）
    ws.write(row, 4, value)
    if i < 3 or i >= 27:
        print('  Excel行' + str(row+1) + ' (4月' + str(i+1) + '日): ' + str(value))

# 更新小计行
po425_sum = sum(po425_data)
pc425_sum = sum(pc425_data)

# 水泥42.5小计在Excel行34（索引33）
ws.write(33, 4, po425_sum)
print()
print('水泥42.5小计（Excel行34）:', po425_sum)

# 新PO42.5小计在Excel行65（索引64）
ws.write(64, 4, pc425_sum)
print('新PO42.5小计（Excel行65）:', pc425_sum)

# 保存文件
output_file = os.path.join(media_dir, '2026福成新厂产值产量台账_4月已填写PC425_PO425.xls')
wb.save(output_file)

print()
print('=== 文件已保存 ===')
print('文件路径:', output_file)
print()
print('填写完成:')
print('  - PO425 (124,105.81) → 水泥42.5（4月1日-30日）')
print('  - PC425 (47,457.83) → 新PO42.5（4月1日-30日）')
