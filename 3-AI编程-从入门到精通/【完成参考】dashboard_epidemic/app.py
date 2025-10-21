from flask import Flask, render_template, jsonify
import pandas as pd
import json
from datetime import datetime

app = Flask(__name__)

# 读取数据
df = pd.read_excel('香港各区疫情数据_20250322.xlsx')

# 将日期转换为字符串格式
df['报告日期'] = pd.to_datetime(df['报告日期']).dt.strftime('%Y-%m-%d')

# 读取香港地图数据
with open('hong_kong_geo.json', 'r', encoding='utf-8') as f:
    hk_geo_data = json.load(f)

@app.route('/')
def index():
    return render_template('index.html')

# 获取疫情趋势数据
@app.route('/api/trend_data')
def get_trend_data():
    # 按日期聚合数据
    trend_data = df.groupby('报告日期').agg({
        '新增确诊': 'sum',
        '累计确诊': 'sum',
        '现存确诊': 'sum',
        '新增康复': 'sum',
        '新增死亡': 'sum'
    }).reset_index()
    
    result = {
        'dates': trend_data['报告日期'].tolist(),
        'new_cases': trend_data['新增确诊'].tolist(),
        'total_cases': trend_data['累计确诊'].tolist(),
        'current_cases': trend_data['现存确诊'].tolist(),
        'recoveries': trend_data['新增康复'].tolist(),
        'deaths': trend_data['新增死亡'].tolist()
    }
    return jsonify(result)

# 获取各区累计确诊数据
@app.route('/api/area_data')
def get_area_data():
    # 获取最新一天的数据
    latest_date = df['报告日期'].max()
    latest_data = df[df['报告日期'] == latest_date]
    
    areas = latest_data['地区名称'].tolist()
    total_cases = latest_data['累计确诊'].tolist()
    
    # 按确诊数排序
    sorted_data = sorted(zip(areas, total_cases), key=lambda x: x[1], reverse=True)
    sorted_areas, sorted_total_cases = zip(*sorted_data) if sorted_data else ([], [])
    
    result = {
        'areas': list(sorted_areas),
        'total_cases': list(sorted_total_cases)
    }
    return jsonify(result)

# 获取风险等级分布
@app.route('/api/risk_distribution')
def get_risk_distribution():
    risk_counts = df.groupby(['地区名称', '风险等级']).size().reset_index(name='count')
    
    # 获取最新数据的各地区风险等级
    latest_date = df['报告日期'].max()
    latest_data = df[df['报告日期'] == latest_date]
    
    risk_counts = latest_data['风险等级'].value_counts()
    
    result = {
        'levels': risk_counts.index.tolist(),
        'counts': risk_counts.values.tolist()
    }
    return jsonify(result)

# 获取发病率数据
@app.route('/api/incidence_rate')
def get_incidence_rate():
    latest_date = df['报告日期'].max()
    latest_data = df[df['报告日期'] == latest_date]
    
    areas = latest_data['地区名称'].tolist()
    rates = latest_data['发病率(每10万人)'].tolist()
    
    # 按发病率排序
    sorted_data = sorted(zip(areas, rates), key=lambda x: x[1], reverse=True)
    sorted_areas, sorted_rates = zip(*sorted_data) if sorted_data else ([], [])
    
    result = {
        'areas': list(sorted_areas),
        'rates': list(sorted_rates)
    }
    return jsonify(result)

# 获取总体统计数据
@app.route('/api/summary')
def get_summary():
    latest_date = df['报告日期'].max()
    latest_data = df[df['报告日期'] == latest_date]
    
    total_new_cases = latest_data['新增确诊'].sum()
    total_cases = latest_data['累计确诊'].sum()
    total_current_cases = latest_data['现存确诊'].sum()
    total_recoveries = latest_data['累计康复'].sum()
    total_deaths = latest_data['累计死亡'].sum()
    
    result = {
        'total_new_cases': int(total_new_cases),
        'total_cases': int(total_cases),
        'total_current_cases': int(total_current_cases),
        'total_recoveries': int(total_recoveries),
        'total_deaths': int(total_deaths),
        'date': latest_date
    }
    return jsonify(result)

# 获取香港地图疫情数据
@app.route('/api/hk_map_data')
def get_hk_map_data():
    latest_date = df['报告日期'].max()
    latest_data = df[df['报告日期'] == latest_date]
    
    # 将数据转换为地图所需的格式
    map_data = []
    for _, row in latest_data.iterrows():
        map_data.append({
            'name': row['地区名称'],
            'value': int(row['累计确诊']),
            'new_cases': int(row['新增确诊']),
            'current_cases': int(row['现存确诊']),
            'incidence_rate': float(row['发病率(每10万人)'])
        })
    
    result = {
        'map_data': map_data,
        'geo_json': hk_geo_data,
        'date': latest_date
    }
    return jsonify(result)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5002)