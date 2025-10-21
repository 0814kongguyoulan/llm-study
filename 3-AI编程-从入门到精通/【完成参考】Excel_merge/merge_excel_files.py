import pandas as pd
import os

# 获取脚本所在目录的绝对路径
script_dir = os.path.dirname(os.path.abspath(__file__))

# 构造Excel文件的绝对路径
basic_info_path = os.path.join(script_dir, '员工基本信息表.xlsx')
performance_path = os.path.join(script_dir, '员工绩效表.xlsx')

# 读取员工基本信息表
basic_info_df = pd.read_excel(basic_info_path)
print("已读取员工基本信息表，共有", len(basic_info_df), "条记录")
print("员工基本信息表字段：", basic_info_df.columns.tolist())

# 读取员工绩效表
performance_df = pd.read_excel(performance_path)
print("\n已读取员工绩效表，共有", len(performance_df), "条记录")
print("员工绩效表字段：", performance_df.columns.tolist())

# 筛选2024年第4季度的绩效数据
q4_2024_perf = performance_df[(performance_df['年度'] == 2024) & (performance_df['季度'] == 4)]
print("\n筛选出2024年第4季度的绩效数据，共有", len(q4_2024_perf), "条记录")

# 检查是否存在员工ID字段作为合并键
if '员工ID' in basic_info_df.columns and '员工ID' in q4_2024_perf.columns:
    # 合并表格，基于员工ID进行左连接（保留基本信息表中的所有员工）
    merged_df = pd.merge(basic_info_df, 
                        q4_2024_perf[['员工ID', '绩效评分']], 
                        on='员工ID', 
                        how='left')
    
    # 重命名绩效评分为更明确的名称
    merged_df = merged_df.rename(columns={'绩效评分': '2024年Q4绩效评分'})
    
    print("\n合并后的表格字段：", merged_df.columns.tolist())
    print("\n合并后的表格前5行预览：")
    print(merged_df.head())
    
    # 保存合并后的结果到新文件
    output_path = os.path.join(script_dir, '员工信息与2024Q4绩效合并表.xlsx')
    merged_df.to_excel(output_path, index=False)
    print(f"\n合并完成！结果已保存到：{output_path}")
else:
    print("\n错误：两个表格中未找到共同的'员工ID'字段，请检查表格结构")
    print("员工基本信息表字段：", basic_info_df.columns.tolist())
    print("员工绩效表字段：", performance_df.columns.tolist())