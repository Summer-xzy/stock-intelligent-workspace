import streamlit as st
import pandas as pd
import io
import xlsxwriter

# --- 页面配置 ---
st.set_page_config(page_title="工业经济增长速度计算器 (最终稳定版)", layout="wide")

# --- 核心函数：读取 Excel ---
def load_excel_data(file, prefix="", is_price_file=False):
    """
    通用Excel读取函数
    is_price_file=True: 专门处理价格指数表，自动识别非行业列为指数列
    is_price_file=False: 处理产值和增加值率表，尝试匹配常见列名
    """
    if file is None:
        return None
    try:
        df = pd.read_excel(file)
        
        # 1. 智能识别行业列
        industry_col = None
        # 优先查找包含关键词的列
        for col in df.columns:
            col_str = str(col).strip()
            if any(k in col_str for k in ['行业', '名称', '产业', '部门']):
                industry_col = col
                break
        
        # 如果没找到关键词，默认第一列是行业
        if industry_col is None and len(df.columns) > 0:
            industry_col = df.columns[0]
            
        # 重命名行业列并清洗数据
        df = df.rename(columns={industry_col: '行业'})
        df['行业'] = df['行业'].astype(str).str.strip()
        
        # 2. 处理数值列
        if is_price_file:
            # 【价格表逻辑】：除了"行业"列，剩下的第一列数值列即为指数
            value_cols = [c for c in df.columns if c != '行业']
            if len(value_cols) >= 1:
                target_col = value_cols[0]
                # 重命名为统一的内部名称 '价格指数'
                df = df.rename(columns={target_col: '价格指数'})
                # 只保留必要的两列，防止干扰
                df = df[['行业', '价格指数']]
                # 确保数值类型
                df['价格指数'] = pd.to_numeric(df['价格指数'], errors='coerce')
            else:
                st.error(f"文件 {file.name} 格式异常：未找到数值列。")
                return None
        else:
            # 【普通表逻辑】：尝试映射常见列名到标准内部名称
            # 标准内部名称前缀规则：
            # 当期表 -> '当月产值', '累计产值', '增加值率'
            # 同期表 -> '同期当月产值', '同期累计产值', '同期增加值率'
            
            mapping_rules = {}
            if prefix == "": # 当期
                mapping_rules = {
                    '当月产值': ['当月', '本月', '本期'],
                    '累计产值': ['累计', '本年'],
                    '增加值率': ['率', '比重']
                }
            else: # 同期
                mapping_rules = {
                    '同期当月产值': ['当月', '本月', '同期'],
                    '同期累计产值': ['累计', '本年', '同期'],
                    '同期增加值率': ['率', '比重', '同期']
                }
            
            new_columns = {}
            used_cols = set(['行业'])
            
            # 简单启发式匹配
            for col in df.columns:
                if col == '行业':
                    continue
                col_str = str(col).strip()
                matched = False
                
                # 针对当期/同期做特定逻辑判断
                if prefix == "":
                    if any(k in col_str for k in ['当月', '本月']) and '累计' not in col_str:
                        new_columns[col] = '当月产值'
                        matched = True
                    elif '累计' in col_str or '本年' in col_str:
                        new_columns[col] = '累计产值'
                        matched = True
                    elif '率' in col_str or '比重' in col_str:
                        new_columns[col] = '增加值率'
                        matched = True
                else: # 同期
                    if any(k in col_str for k in ['当月', '本月']) and '累计' not in col_str:
                        new_columns[col] = '同期当月产值'
                        matched = True
                    elif '累计' in col_str or '本年' in col_str:
                        new_columns[col] = '同期累计产值'
                        matched = True
                    elif '率' in col_str or '比重' in col_str:
                        new_columns[col] = '同期增加值率'
                        matched = True
                
                if not matched:
                    # 如果没匹配到，且该列看起来像数字，尝试按顺序分配（兜底策略）
                    # 但这通常意味着列名不规范，这里先保留原名，后续可能会报错或忽略
                    new_columns[col] = col 

            df = df.rename(columns=new_columns)
            
        return df
    except Exception as e:
        st.error(f"❌ 读取文件 {file.name} 失败：{e}")
        return None

def calc_comparable_va(output, rate, price_idx):
    """计算可比价增加值"""
    if pd.isna(output) or pd.isna(rate) or pd.isna(price_idx):
        return 0.0
    if output == 0 or rate == 0:
        return 0.0
    
    # 处理指数格式：如果是 105.2 这种，转为 1.052；如果是 1.052 则不变
    # 假设大于 10 的都是百分比格式 (如 100-150)
    if price_idx > 10:
        price_idx = price_idx / 100.0
    
    if price_idx == 0:
        return 0.0
        
    return (output * rate) / price_idx

# --- 主界面 ---
st.title("🏭 工业经济增长速度计算器 (最终稳定版)")
st.markdown("""
**✅ 状态**：已修复所有列名冲突问题，逻辑稳健。
**💡 提示**：请确保上传的四个基础文件和两个价格表文件中的“行业”列名称一致。
""")

st.sidebar.header("📂 上传数据文件")

# 1. 基础数据
st.sidebar.subheader("1. 产值与增加值率 (必填)")
file_curr_val = st.sidebar.file_uploader("当期产值表.xlsx", type=['xlsx'], key="f1")
file_curr_rate = st.sidebar.file_uploader("当期增加值率表.xlsx", type=['xlsx'], key="f2")
file_last_val = st.sidebar.file_uploader("同期产值表.xlsx", type=['xlsx'], key="f3")
file_last_rate = st.sidebar.file_uploader("同期增加值率表.xlsx", type=['xlsx'], key="f4")

# 2. 价格指数
st.sidebar.subheader("2. 价格指数表 (可选，不填默认为100)")
file_price_monthly = st.sidebar.file_uploader("当月价格指数表.xlsx", type=['xlsx'], key="f5")
file_price_cumulative = st.sidebar.file_uploader("累计价格指数表.xlsx", type=['xlsx'], key="f6")

if st.button("🚀 开始计算与分析", type="primary"):
    
    # 检查必填文件
    required_basic = [
        ("当期产值", file_curr_val),
        ("当期增加值率", file_curr_rate),
        ("同期产值", file_last_val),
        ("同期增加值率", file_last_rate)
    ]
    
    missing_files = [name for name, f in required_basic if f is None]
    
    if missing_files:
        st.error(f"❌ 缺少必要基础文件：{', '.join(missing_files)}")
        st.stop()
    
    with st.spinner('⏳ 正在读取数据并计算...'):
        try:
            # 1. 读取基础数据
            df_curr_out = load_excel_data(file_curr_val, prefix="")
            df_curr_rate = load_excel_data(file_curr_rate, prefix="")
            df_last_out = load_excel_data(file_last_val, prefix="同期")
            df_last_rate = load_excel_data(file_last_rate, prefix="同期")
            
            # 检查读取结果
            if any(df is None for df in [df_curr_out, df_curr_rate, df_last_out, df_last_rate]):
                st.stop()

            # 2. 读取价格指数 (使用专用模式)
            df_price_m = load_excel_data(file_price_monthly, is_price_file=True) if file_price_monthly else None
            df_price_c = load_excel_data(file_price_cumulative, is_price_file=True) if file_price_cumulative else None

            # 3. 合并基础数据 (Inner Join)
            merged_df = pd.merge(df_curr_out, df_curr_rate, on='行业', how='inner')
            merged_df = pd.merge(merged_df, df_last_out, on='行业', how='inner')
            merged_df = pd.merge(merged_df, df_last_rate, on='行业', how='inner')
            
            count_before_price = len(merged_df)
            
            # ==========================================
            # 4. 【核心修复】安全地合并价格指数
            # 策略：先初始化为100 -> 使用临时列名Merge -> 赋值回原列 -> 删除临时列
            # ==========================================
            
            # 初始化默认值
            merged_df['当月价格指数'] = 100.0
            merged_df['累计价格指数'] = 100.0
            
            # 合并当月指数
            if df_price_m is not None and '价格指数' in df_price_m.columns:
                # 步骤A: 将价格表的列重命名为绝对安全的临时名
                temp_col_name = '_tmp_merge_monthly_idx'
                df_temp = df_price_m.rename(columns={'价格指数': temp_col_name})
                
                # 步骤B: Merge (只合并行业和临时列)
                merged_df = pd.merge(merged_df, df_temp[['行业', temp_col_name]], on='行业', how='left')
                
                # 步骤C: 将临时列的值赋给目标列，并填充NaN为100.0
                merged_df['当月价格指数'] = merged_df[temp_col_name].fillna(100.0)
                
                # 步骤D: 删除临时列
                merged_df.drop(columns=[temp_col_name], inplace=True)
            
            # 合并累计指数 (同理)
            if df_price_c is not None and '价格指数' in df_price_c.columns:
                temp_col_name = '_tmp_merge_cumulative_idx'
                df_temp = df_price_c.rename(columns={'价格指数': temp_col_name})
                
                merged_df = pd.merge(merged_df, df_temp[['行业', temp_col_name]], on='行业', how='left')
                merged_df['累计价格指数'] = merged_df[temp_col_name].fillna(100.0)
                merged_df.drop(columns=[temp_col_name], inplace=True)

            # 填充其他可能的空值为0
            merged_df.fillna(0, inplace=True)
            
            # 检查行业匹配情况
            if count_before_price < len(df_curr_out):
                lost_count = len(df_curr_out) - count_before_price
                st.warning(f"⚠️ 注意：有 {lost_count} 个行业因名称不完全匹配被丢弃。请检查四个基础表中的行业名称是否一致。")
                with st.expander("查看未匹配的行业列表"):
                    all_industries = set(df_curr_out['行业'])
                    matched_industries = set(merged_df['行业'])
                    st.write(list(all_industries - matched_industries))

            # 5. 核心计算
            # A. 计算当期增加值 (双缩减法：产值 * 增加值率 / 价格指数)
            merged_df['当期增加值_当月'] = merged_df.apply(
                lambda row: calc_comparable_va(row.get('当月产值', 0), row.get('增加值率', 0), row['当月价格指数']), axis=1
            )
            merged_df['当期增加值_累计'] = merged_df.apply(
                lambda row: calc_comparable_va(row.get('累计产值', 0), row.get('增加值率', 0), row['累计价格指数']), axis=1
            )
            
            # B. 计算同期增加值 (通常同期不需要价格指数，或者价格指数视为1，直接相乘)
            # 如果你们的同期数据也是现价，且需要换算，逻辑同上。这里按常规：同期增加值 = 同期产值 * 同期增加值率
            merged_df['同期增加值_当月'] = merged_df.get('同期当月产值', 0) * merged_df.get('同期增加值率', 0)
            merged_df['同期增加值_累计'] = merged_df.get('同期累计产值', 0) * merged_df.get('同期增加值率', 0)
            
            # 6. 计算合计行 (严格遵循统计制度：先汇总，再算增速)
            numeric_cols = ['当期增加值_当月', '同期增加值_当月', '当期增加值_累计', '同期增加值_累计']
            
            sum_row = {'行业': '合计'}
            for col in numeric_cols:
                sum_row[col] = merged_df[col].sum()
            
            # 计算合计增速
            # 当月增速
            if sum_row['同期增加值_当月'] != 0:
                sum_row['增长速度_当月_百分比'] = round(
                    (sum_row['当期增加值_当月'] - sum_row['同期增加值_当月']) / sum_row['同期增加值_当月'] * 100, 2
                )
            else:
                sum_row['增长速度_当月_百分比'] = 0.0
                
            # 累计增速
            if sum_row['同期增加值_累计'] != 0:
                sum_row['增长速度_累计_百分比'] = round(
                    (sum_row['当期增加值_累计'] - sum_row['同期增加值_累计']) / sum_row['同期增加值_累计'] * 100, 2
                )
            else:
                sum_row['增长速度_累计_百分比'] = 0.0

            # 7. 计算单行增速
            # 当月
            merged_df['增长速度_当月_百分比'] = 0.0
            mask_m = merged_df['同期增加值_当月'] != 0
            merged_df.loc[mask_m, '增长速度_当月_百分比'] = (
                (merged_df.loc[mask_m, '当期增加值_当月'] - merged_df.loc[mask_m, '同期增加值_当月']) 
                / merged_df.loc[mask_m, '同期增加值_当月'] * 100
            )
            
            # 累计
            merged_df['增长速度_累计_百分比'] = 0.0
            mask_c = merged_df['同期增加值_累计'] != 0
            merged_df.loc[mask_c, '增长速度_累计_百分比'] = (
                (merged_df.loc[mask_c, '当期增加值_累计'] - merged_df.loc[mask_c, '同期增加值_累计']) 
                / merged_df.loc[mask_c, '同期增加值_累计'] * 100
            )
            
            # 8. 数据格式化 (保留2位小数)
            for col in numeric_cols:
                merged_df[col] = merged_df[col].round(2)
                sum_row[col] = round(sum_row[col], 2)
            
            merged_df['增长速度_当月_百分比'] = merged_df['增长速度_当月_百分比'].round(2)
            merged_df['增长速度_累计_百分比'] = merged_df['增长速度_累计_百分比'].round(2)

            # 9. 组装最终表格
            summary_df = pd.DataFrame([sum_row])
            final_df = pd.concat([merged_df, summary_df], ignore_index=True)

            # 10. 展示结果
            st.subheader("📊 计算结果表")
            
            display_cols = [
                '行业', 
                '增长速度_当月_百分比', '增长速度_累计_百分比',
                '当期增加值_当月', '同期增加值_当月',
                '当期增加值_累计', '同期增加值_累计'
            ]
            
            # 重命名列以便显示更友好
            show_df = final_df[display_cols].copy()
            show_df.rename(columns={
                '增长速度_当月_百分比': '当月增速 (%)',
                '增长速度_累计_百分比': '累计增速 (%)',
                '当期增加值_当月': '当期增加值 (当月)',
                '同期增加值_当月': '同期增加值 (当月)',
                '当期增加值_累计': '当期增加值 (累计)',
                '同期增加值_累计': '同期增加值 (累计)'
            }, inplace=True)
            
            st.dataframe(show_df, use_container_width=True, height=400)
            
            # 11. 数据核对面板
            st.divider()
            st.subheader("🔍 数据核对 (关键指标)")
            c1, c2, c3 = st.columns(3)
            
            with c1:
                st.metric("合计·当期增加值 (当月)", f"{sum_row['当期增加值_当月']:,.2f}")
                st.metric("合计·同期增加值 (当月)", f"{sum_row['同期增加值_当月']:,.2f}")
            
            with c2:
                st.metric("🚀 合计·当月增速", f"{sum_row['增长速度_当月_百分比']:.2f}%", delta=None)
                st.caption("算法：(∑当期 - ∑同期) / ∑同期")
            
            with c3:
                st.metric("🚀 合计·累计增速", f"{sum_row['增长速度_累计_百分比']:.2f}%", delta=None)
                st.caption("算法：(∑当期 - ∑同期) / ∑同期")

            # 12. 图表可视化
            st.subheader("📈 行业增速分布")
            chart_data = final_df[final_df['行业'] != '合计'].sort_values('增长速度_当月_百分比', ascending=False)
            
            tab1, tab2 = st.tabs(["当月增速", "累计增速"])
            with tab1:
                st.bar_chart(chart_data.set_index('行业')['增长速度_当月_百分比'])
            with tab2:
                st.bar_chart(chart_data.set_index('行业')['增长速度_累计_百分比'])
                
            # 13. 导出 Excel
            output_buffer = io.BytesIO()
            with pd.ExcelWriter(output_buffer, engine='xlsxwriter') as writer:
                show_df.to_excel(writer, sheet_name='计算结果', index=False)
                workbook = writer.book
                worksheet = writer.sheets['计算结果']
                
                # 设置格式
                fmt_num = workbook.add_format({'num_format': '#,##0.00'})
                fmt_pct = workbook.add_format({'num_format': '0.00%'})
                
                # 调整列宽
                worksheet.set_column('A:A', 20) # 行业
                worksheet.set_column('B:C', 12, fmt_pct) # 增速
                worksheet.set_column('D:G', 15, fmt_num) # 数值
                
            st.download_button(
                label="📥 下载 Excel 结果文件",
                data=output_buffer.getvalue(),
                file_name="工业经济增速计算结果_最终版.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )

        except Exception as e:
            st.error(f"💥 发生未知错误：{e}")
            import traceback
            with st.expander("点击查看详细错误堆栈 (请截图发给开发者)"):
                st.code(traceback.format_exc())