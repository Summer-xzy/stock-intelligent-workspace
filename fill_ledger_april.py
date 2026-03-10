import pandas as pd
import os
from openpyxl import load_workbook
from openpyxl.styles import Font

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
print('Sheet2数据:')
print(df_sheet2[['日期', 'PC425', 'PO425']].head(10))
print('...')
print(df_sheet2[['日期', 'PC425', 'PO425']].tail(5))
print()

# 提取PC425和PO425数据（前30天）
pc425_data = df_sheet2['PC425'].iloc[:30].tolist()
po425_data = df_sheet2['PO425'].iloc[:30].tolist()

print('PC425数据条数:', len(pc425_data))
print('PO425数据条数:', len(po425_data))
print('PC425总和:', sum(pc425_data))
print('PO425总和:', sum(po425_data))
print()

# 打开台账文件
wb = load_workbook(file_ledger)
ws = wb['4月']  # 4月sheet

print('=== 填写数据到账台4月表 ===')
print()

# 填写PO425到水泥42.5（行3-32，列4）
print('填写PO425到水泥42.5（行4-33）...')
for i, value in enumerate(po425_data):
    row = 4 + i  # 行4对应4月1日（Excel行号从1开始，行3是标题）
    ws.cell(row=row, column=5, value=value)  # 列5是完工入库数量（列E）
    if i < 3 or i >= 27:
        print('  行' + str(row) + ' (4月' + str(i+1) + '日): ' + str(value))

# 填写PC425到新PO42.5（行35-64，列4）
print()
print('填写PC425到新PO42.5（行35-64）...')
for i, value in enumerate(pc425_data):
    row = 35 + i  # 行35对应4月1日
    ws.cell(row=row, column=5, value=value)
    if i < 3 or i >= 27:
        print('  行' + str(row) + ' (4月' + str(i+1) + '日): ' + str(value))

# 更新小计行
po425_sum = sum(po425_data)
pc425_sum = sum(pc425_data)

# 水泥42.5小计在行34
ws.cell(row=34, column=5, value=po425_sum)
print()
print('水泥42.5小计（行34）:', po425_sum)

# 新PO42.5小计在行65
ws.cell(row=65, column=5, value=pc425_sum)
print('新PO42.5小计（行65）:', pc425_sum)

# 保存文件
output_file = os.path.join(media_dir, '2026福成新厂产值产量台账_4月已填写PC425_PO425.xlsx')
wb.save(output_file)

print()
print('=== 文件已保存 ===')
print('文件路径:', output_file)
print()
print('填写完成:')
print('  - PO425 → 水泥42.5（4月1日-30日）')
print('  - PC425 → 新PO42.5（4月1日-30日）')
