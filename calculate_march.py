import pandas as pd
import os
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment

media_dir = r'C:\Users\52616\.openclaw\media\inbound'

# 找到原始生产报表文件
file2 = None
for f in os.listdir(media_dir):
    if 'cdde1b30' in f:
        file2 = os.path.join(media_dir, f)
        break

print('=== 计算3月PC425和PO425 ===')
print('文件:', file2)
print()
print('计算规则:')
print('  PC425 = A磨 + B磨 + C磨')
print('  PO425 = A磨标准 + B磨标准 + C磨标准')
print()

# 存储结果
data_rows = []

# 3月有31天，从索引59开始
march_start_idx = 59

# 3月有31天
for day in range(31):
    sheet_idx = march_start_idx + day
    day_num = day + 1
    
    try:
        df_daily = pd.read_excel(file2, sheet_name=sheet_idx, header=None)
        
        # 从每日报表中提取当日产量（列1）
        a_mo = df_daily.iloc[28, 1] if pd.notna(df_daily.iloc[28, 1]) else 0   # A磨
        a_std = df_daily.iloc[29, 1] if pd.notna(df_daily.iloc[29, 1]) else 0  # A磨标准
        b_mo = df_daily.iloc[30, 1] if pd.notna(df_daily.iloc[30, 1]) else 0   # B磨
        b_std = df_daily.iloc[31, 1] if pd.notna(df_daily.iloc[31, 1]) else 0  # B磨标准
        c_std = df_daily.iloc[32, 1] if pd.notna(df_daily.iloc[32, 1]) else 0  # C磨标准
        c_mo = df_daily.iloc[33, 1] if pd.notna(df_daily.iloc[33, 1]) else 0   # C磨
        
        # 计算PC425 = A磨 + B磨 + C磨
        pc425 = a_mo + b_mo + c_mo
        
        # 计算PO425 = A磨标准 + B磨标准 + C磨标准
        po425 = a_std + b_std + c_std
        
        data_rows.append({
            '日期': '3月' + str(day_num) + '日',
            'A磨': round(float(a_mo), 3),
            'A磨标准': round(float(a_std), 3),
            'B磨': round(float(b_mo), 3),
            'B磨标准': round(float(b_std), 3),
            'C磨标准': round(float(c_std), 3),
            'C磨': round(float(c_mo), 3),
            'PC425': round(float(pc425), 3),
            'PO425': round(float(po425), 3)
        })
        
        if day_num <= 5 or day_num >= 27:
            print('3月' + str(day_num) + '日: PC425=' + str(round(pc425, 2)) + ', PO425=' + str(round(po425, 2)))
        
    except Exception as e:
        print('3月' + str(day_num) + '日 错误: ' + str(e))
        data_rows.append({
            '日期': '3月' + str(day_num) + '日',
            'A磨': 0, 'A磨标准': 0, 'B磨': 0, 'B磨标准': 0,
            'C磨标准': 0, 'C磨': 0, 'PC425': 0, 'PO425': 0
        })

print()

# 创建DataFrame
df_result = pd.DataFrame(data_rows)

# 计算总和
total_pc425 = df_result['PC425'].sum()
total_po425 = df_result['PO425'].sum()
print('3月PC425总产量:', round(total_pc425, 2))
print('3月PO425总产量:', round(total_po425, 2))

# 保存到新的Excel文件
output_file = os.path.join(media_dir, '3月2025生产报表_计算结果.xlsx')

# 使用openpyxl创建格式化的表格
wb = Workbook()
ws = wb.active
ws.title = '3月数据'

# 写入标题
headers = ['日期', 'A磨', 'A磨标准', 'B磨', 'B磨标准', 'C磨标准', 'C磨', 'PC425', 'PO425']
for col, header in enumerate(headers, 1):
    cell = ws.cell(row=1, column=col, value=header)
    cell.font = Font(bold=True)
    cell.alignment = Alignment(horizontal='center')

# 写入数据
for row_idx, row_data in enumerate(data_rows, 2):
    ws.cell(row=row_idx, column=1, value=row_data['日期'])
    ws.cell(row=row_idx, column=2, value=row_data['A磨'])
    ws.cell(row=row_idx, column=3, value=row_data['A磨标准'])
    ws.cell(row=row_idx, column=4, value=row_data['B磨'])
    ws.cell(row=row_idx, column=5, value=row_data['B磨标准'])
    ws.cell(row=row_idx, column=6, value=row_data['C磨标准'])
    ws.cell(row=row_idx, column=7, value=row_data['C磨'])
    ws.cell(row=row_idx, column=8, value=row_data['PC425'])
    ws.cell(row=row_idx, column=9, value=row_data['PO425'])

# 添加合计行
sum_row = len(data_rows) + 2
ws.cell(row=sum_row, column=1, value='合计')
ws.cell(row=sum_row, column=1).font = Font(bold=True)
ws.cell(row=sum_row, column=8, value=round(total_pc425, 3))
ws.cell(row=sum_row, column=9, value=round(total_po425, 3))

# 调整列宽
for col in range(1, 10):
    ws.column_dimensions[chr(64 + col)].width = 15

# 保存文件
wb.save(output_file)

print()
print('=== 文件已保存 ===')
print('文件路径:', output_file)
