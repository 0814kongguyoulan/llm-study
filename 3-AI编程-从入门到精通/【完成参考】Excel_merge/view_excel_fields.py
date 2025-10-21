import pandas as pd
import os

# 获取脚本所在目录的绝对路径
script_dir = os.path.dirname(os.path.abspath(__file__))

# 构造Excel文件的绝对路径
basic_info_path = os.path.join(script_dir, '员工基本信息表.xlsx')
performance_path = os.path.join(script_dir, '员工绩效表.xlsx')

# 读取员工基本信息表
basic_info_df = pd.read_excel(basic_info_path)
# 读取员工绩效表
performance_df = pd.read_excel(performance_path)

# 查看基本信息表的字段
print("员工基本信息表字段：")
print(basic_info_df.columns.tolist())
print("\n员工基本信息表数据预览：")
print(basic_info_df.head(3))  # 显示前3行数据以便了解数据结构

# 查看绩效表的字段
print("\n员工绩效表字段：")
print(performance_df.columns.tolist())
print("\n员工绩效表数据预览：")
print(performance_df.head(3))  # 显示前3行数据以便了解数据结构

# 查看数据类型信息
print("\n员工基本信息表数据类型：")
print(basic_info_df.dtypes)

print("\n员工绩效表数据类型：")
print(performance_df.dtypes)