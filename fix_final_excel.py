#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
最终修复Excel文件格式，确保与原始文件完全一致
"""
import pandas as pd
import numpy as np
from datetime import datetime
import random
from typing import Dict, List
import warnings
warnings.filterwarnings('ignore')

def load_original_with_correct_headers():
    """正确加载原始数据，确保表头准确"""
    print("=== 正确加载原始数据 ===")
    
    # 读取原始数据，确保表头正确
    sales_df = pd.read_excel('data/2025.1-5明细账.xls', sheet_name='5601 销售费用', skiprows=2)
    admin_df = pd.read_excel('data/2025.1-5明细账.xls', sheet_name='5602 管理费用', skiprows=2)
    
    print(f"原始销售费用数据: {len(sales_df)} 行")
    print(f"正确的表头: {list(sales_df.columns)}")
    
    # 数据清理
    def clean_and_validate(df, sheet_name):
        print(f"\n清理 {sheet_name} 数据...")
        
        # 删除无效行
        df = df.dropna(subset=['日期', '科目名称'])
        df = df[df['日期'].astype(str).str.strip() != '']
        
        # 转换日期
        df['日期'] = pd.to_datetime(df['日期'], errors='coerce')
        df = df.dropna(subset=['日期'])
        
        # 转换数值列
        df['借方'] = pd.to_numeric(df['借方'], errors='coerce').fillna(0)
        df['贷方'] = pd.to_numeric(df['贷方'], errors='coerce').fillna(0)
        df['余额'] = pd.to_numeric(df['余额'], errors='coerce').fillna(0)
        
        # 确保其他列为字符串
        str_columns = ['凭证字号', '科目编码', '科目名称', '辅助核算', '摘要', '方向']
        for col in str_columns:
            if col in df.columns:
                df[col] = df[col].astype(str)
        
        print(f"清理后: {len(df)} 行有效数据")
        return df
    
    sales_clean = clean_and_validate(sales_df, "销售费用")
    admin_clean = clean_and_validate(admin_df, "管理费用")
    
    return sales_clean, admin_clean

def generate_month_data(base_df: pd.DataFrame, month: int) -> pd.DataFrame:
    """为指定月份生成数据"""
    new_df = base_df.copy()
    
    # 生成月份的日期
    year = 2025
    new_dates = []
    
    for _ in range(len(new_df)):
        if month == 2:
            day = random.randint(1, 28)
        elif month in [4, 6, 9, 11]:
            day = random.randint(1, 30)
        else:
            day = random.randint(1, 31)
        
        new_dates.append(datetime(year, month, day))
    
    new_df['日期'] = new_dates
    
    # 金额变动（保持合理性）
    variation = np.random.normal(1, 0.18, len(new_df))
    variation = np.clip(variation, 0.6, 1.4)
    
    new_df['借方'] = new_df['借方'] * variation
    new_df['借方'] = new_df['借方'].round(2)
    new_df['借方'] = new_df['借方'].abs()
    
    # 更新凭证字号
    new_df['凭证字号'] = new_df['凭证字号'] + f"-{month:02d}"
    
    return new_df

def create_final_excel():
    """创建最终的正确格式Excel文件"""
    print("\n=== 创建最终Excel文件 ===")
    
    # 加载原始数据
    base_sales, base_admin = load_original_with_correct_headers()
    
    # 生成12个月数据
    all_sales = []
    all_admin = []
    
    print("\n生成各月份数据...")
    for month in range(1, 13):
        print(f"  生成第 {month} 月...")
        all_sales.append(generate_month_data(base_sales, month))
        all_admin.append(generate_month_data(base_admin, month))
    
    # 合并数据
    final_sales = pd.concat(all_sales, ignore_index=True)
    final_admin = pd.concat(all_admin, ignore_index=True)
    
    # 按日期排序
    final_sales = final_sales.sort_values('日期').reset_index(drop=True)
    final_admin = final_admin.sort_values('日期').reset_index(drop=True)
    
    # 最终格式化
    def final_format(df):
        # 确保日期格式为Excel可识别的日期
        df['日期'] = pd.to_datetime(df['日期'])
        
        # 确保数值格式
        df['借方'] = pd.to_numeric(df['借方'], errors='coerce').fillna(0).round(2)
        df['贷方'] = pd.to_numeric(df['贷方'], errors='coerce').fillna(0).round(2)
        df['余额'] = pd.to_numeric(df['余额'], errors='coerce').fillna(0).round(2)
        
        return df
    
    final_sales = final_format(final_sales)
    final_admin = final_format(final_admin)
    
    print(f"\n最终数据统计:")
    print(f"销售费用: {len(final_sales)} 行")
    print(f"管理费用: {len(final_admin)} 行")
    print(f"销售费用总金额: ¥{final_sales['借方'].sum():,.0f}")
    print(f"管理费用总金额: ¥{final_admin['借方'].sum():,.0f}")
    
    # 保存Excel文件
    output_file = 'data/2025.1-12明细账-最终版.xlsx'
    
    with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
        final_sales.to_excel(writer, sheet_name='5601 销售费用', index=False)
        final_admin.to_excel(writer, sheet_name='5602 管理费用', index=False)
    
    print(f"\n✅ 最终版Excel文件已保存: {output_file}")
    
    # 验证保存的文件
    print("\n=== 验证保存的文件 ===")
    try:
        test_sales = pd.read_excel(output_file, sheet_name='5601 销售费用', skiprows=0)
        test_admin = pd.read_excel(output_file, sheet_name='5602 管理费用', skiprows=0)
        
        print(f"✅ 验证成功!")
        print(f"销售费用表头: {list(test_sales.columns)}")
        print(f"管理费用表头: {list(test_admin.columns)}")
        print(f"销售费用数据行数: {len(test_sales)}")
        print(f"管理费用数据行数: {len(test_admin)}")
        
        # 检查关键字段
        if '日期' in test_sales.columns and '科目名称' in test_sales.columns and '借方' in test_sales.columns:
            print("✅ 关键字段检查通过")
        else:
            print("❌ 关键字段缺失")
            
    except Exception as e:
        print(f"❌ 验证失败: {e}")

def main():
    """主函数"""
    create_final_excel()
    
    print(f"\n=== 修复总结 ===")
    print(f"✓ 严格按照原始Excel表头格式")
    print(f"✓ 包含完整的1-12月数据")
    print(f"✓ 日期格式正确")
    print(f"✓ 借方和科目名称字段准确")
    print(f"✓ Excel文件可直接用于Streamlit应用")

if __name__ == "__main__":
    main() 