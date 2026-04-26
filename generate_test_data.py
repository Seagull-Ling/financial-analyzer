from typing import List, Dict, Any, Tuple
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import os
from openpyxl import Workbook
from openpyxl.utils.dataframe import dataframe_to_rows

DEPARTMENTS = [
    "市场部", "销售部", "行政部", "财务部", "人力资源部",
    "技术部", "运营部", "客服部", "采购部", "研发部"
]

SALES_EXPENSE_SUBJECTS: Dict[str, List[Tuple[str, float]]] = {
    "营销费": [
        ("推广费", 0.4),
        ("广告宣传费", 0.3),
        ("线上推广", 0.2),
        ("线下推广", 0.1),
    ],
    "差旅费": [
        ("交通费", 0.5),
        ("住宿费", 0.3),
        ("出差补助", 0.2),
    ],
    "业务招待费": [
        ("餐饮招待", 0.6),
        ("礼品", 0.3),
        ("娱乐招待", 0.1),
    ],
    "运输费": [
        ("物流费", 0.5),
        ("快递费", 0.3),
        ("装卸费", 0.2),
    ],
    "广告费": [
        ("媒体广告", 0.5),
        ("网络广告", 0.3),
        ("户外广告", 0.2),
    ],
}

ADMIN_EXPENSE_SUBJECTS: Dict[str, List[Tuple[str, float]]] = {
    "办公费": [
        ("房租", 0.5),
        ("办公用品", 0.2),
        ("水电费", 0.15),
        ("物业费", 0.15),
    ],
    "管理人员职工薪酬": [
        ("工资", 0.6),
        ("社保", 0.25),
        ("公积金", 0.15),
    ],
    "折旧费": [
        ("固定资产折旧", 0.7),
        ("无形资产摊销", 0.3),
    ],
    "咨询费": [
        ("法律咨询", 0.4),
        ("审计费", 0.3),
        ("管理咨询", 0.3),
    ],
    "员工福利费": [
        ("节日福利", 0.4),
        ("团建费用", 0.3),
        ("体检费", 0.3),
    ],
}

DEPARTMENT_SUBJECT_PREFERENCES: Dict[str, Dict[str, float]] = {
    "市场部": {"营销费": 0.4, "广告费": 0.3, "业务招待费": 0.2, "差旅费": 0.1},
    "销售部": {"差旅费": 0.4, "业务招待费": 0.3, "运输费": 0.2, "营销费": 0.1},
    "行政部": {"办公费": 0.5, "员工福利费": 0.2, "折旧费": 0.2, "咨询费": 0.1},
    "财务部": {"办公费": 0.3, "咨询费": 0.3, "折旧费": 0.2, "员工福利费": 0.2},
    "人力资源部": {"管理人员职工薪酬": 0.4, "员工福利费": 0.3, "办公费": 0.2, "咨询费": 0.1},
    "技术部": {"折旧费": 0.4, "办公费": 0.3, "咨询费": 0.2, "员工福利费": 0.1},
    "运营部": {"办公费": 0.3, "差旅费": 0.2, "运输费": 0.2, "员工福利费": 0.3},
    "客服部": {"办公费": 0.3, "员工福利费": 0.3, "差旅费": 0.2, "业务招待费": 0.2},
    "采购部": {"运输费": 0.4, "差旅费": 0.3, "办公费": 0.2, "业务招待费": 0.1},
    "研发部": {"折旧费": 0.3, "咨询费": 0.3, "办公费": 0.2, "员工福利费": 0.2},
}

SUMMARIES: List[str] = [
    "支付{third}费用",
    "{month}月{third}支出",
    "报销{third}费用",
    "支付{subject}-{third}",
    "季度{third}费用结算",
    "月度{third}支出",
    "支付供应商{third}款",
    "{third}费用报销",
    "办公用{third}采购",
    "员工{third}补贴",
]

def generate_random_date(year: int = 2025) -> datetime:
    """生成随机日期，偏向旅游旺季（5-10月）"""
    month_weights = [
        0.03,  # 1月
        0.04,  # 2月
        0.05,  # 3月
        0.06,  # 4月
        0.12,  # 5月
        0.14,  # 6月
        0.16,  # 7月
        0.15,  # 8月
        0.10,  # 9月
        0.08,  # 10月
        0.04,  # 11月
        0.03,  # 12月
    ]
    
    month = np.random.choice(range(1, 13), p=month_weights)
    day = random.randint(1, 28)
    
    return datetime(year, month, day)

def generate_amount(subject: str, third_level: str) -> float:
    """根据科目生成合理的金额"""
    base_amounts: Dict[str, float] = {
        "营销费": 5000,
        "差旅费": 2000,
        "业务招待费": 1500,
        "运输费": 3000,
        "广告费": 8000,
        "办公费": 1000,
        "管理人员职工薪酬": 15000,
        "折旧费": 5000,
        "咨询费": 3000,
        "员工福利费": 2000,
    }
    
    third_level_multipliers: Dict[str, float] = {
        "推广费": 1.2,
        "广告宣传费": 1.5,
        "房租": 2.0,
        "工资": 1.5,
        "社保": 1.0,
        "固定资产折旧": 1.3,
        "法律咨询": 1.2,
    }
    
    base = base_amounts.get(subject, 2000)
    multiplier = third_level_multipliers.get(third_level, 1.0)
    
    amount = base * multiplier * np.random.lognormal(0, 0.5)
    return round(amount, 2)

def select_department(expense_type: str) -> str:
    """根据费用类型选择部门"""
    if expense_type == "销售费用":
        departments = ["市场部", "销售部", "运营部"]
        weights = [0.4, 0.4, 0.2]
    else:
        departments = ["行政部", "财务部", "人力资源部", "技术部"]
        weights = [0.35, 0.25, 0.2, 0.2]
    
    return np.random.choice(departments, p=weights)

def select_subject_by_department(department: str, expense_type: str) -> Tuple[str, str, float]:
    """根据部门偏好选择二级科目和三级科目"""
    if expense_type == "销售费用":
        subjects = SALES_EXPENSE_SUBJECTS
        first_level = "销售费用"
    else:
        subjects = ADMIN_EXPENSE_SUBJECTS
        first_level = "管理费用"
    
    prefs = DEPARTMENT_SUBJECT_PREFERENCES.get(department, {})
    
    valid_subjects = [s for s in subjects.keys() if s in prefs]
    if not valid_subjects:
        valid_subjects = list(subjects.keys())
        weights = [1.0 / len(valid_subjects)] * len(valid_subjects)
    else:
        weights = [prefs[s] for s in valid_subjects]
        total = sum(weights)
        weights = [w / total for w in weights]
    
    subject = np.random.choice(valid_subjects, p=weights)
    
    third_levels = subjects[subject]
    third_names = [t[0] for t in third_levels]
    third_weights = [t[1] for t in third_levels]
    
    third_level = np.random.choice(third_names, p=third_weights)
    amount = generate_amount(subject, third_level)
    
    subject_name = f"{first_level}-{subject}-{third_level}"
    
    return subject_name, third_level, amount

def generate_record(record_id: int, expense_type: str) -> Dict[str, Any]:
    """生成单条费用记录"""
    date = generate_random_date()
    month_name = f"{date.month}月"
    
    department = select_department(expense_type)
    subject_name, third_level, amount = select_subject_by_department(department, expense_type)
    
    summary = random.choice(SUMMARIES).format(
        third=third_level,
        subject=subject_name.split('-')[1],
        month=month_name
    )
    
    return {
        "日期": date.strftime("%Y-%m-%d"),
        "凭证字": "记",
        "凭证号": f"{date.month}{random.randint(100, 999)}",
        "摘要": summary,
        "科目名称": subject_name,
        "借方": amount,
        "贷方": 0.0,
        "余额": 0.0,
        "部门": department,
    }

def generate_test_data(total_records: int = 1000) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """生成测试数据，分为销售费用和管理费用"""
    sales_ratio = 0.55
    sales_count = int(total_records * sales_ratio)
    admin_count = total_records - sales_count
    
    sales_records: List[Dict[str, Any]] = []
    admin_records: List[Dict[str, Any]] = []
    
    for i in range(sales_count):
        sales_records.append(generate_record(i + 1, "销售费用"))
    
    for i in range(admin_count):
        admin_records.append(generate_record(sales_count + i + 1, "管理费用"))
    
    sales_df = pd.DataFrame(sales_records)
    admin_df = pd.DataFrame(admin_records)
    
    sales_df = sales_df.sort_values("日期").reset_index(drop=True)
    admin_df = admin_df.sort_values("日期").reset_index(drop=True)
    
    return sales_df, admin_df

def save_to_excel_v2(sales_df: pd.DataFrame, admin_df: pd.DataFrame, output_path: str) -> None:
    """
    使用openpyxl直接创建Excel文件，确保格式符合代码要求
    
    关键格式要求（基于代码分析）：
    - 代码使用 skiprows=2 跳过前2行
    - 跳过之后，第3行（Excel行号3）会被当作列名
    - 第4行及以后是实际数据
    
    所以Excel结构应该是：
    - 行1（Excel行号1）：科目编码信息 （跳过）
    - 行2（Excel行号2）：空行或其他信息 （跳过）
    - 行3（Excel行号3）：列名（日期、凭证字、凭证号、摘要、科目名称、借方、贷方、余额、部门）
    - 行4+（Excel行号4+）：实际数据
    """
    wb = Workbook()
    
    sales_ws = wb.active
    sales_ws.title = '5601 销售费用'
    
    col_names = ['日期', '凭证字', '凭证号', '摘要', '科目名称', '借方', '贷方', '余额', '部门']
    
    sales_ws.append(['科目编码', 5601, '科目名称', '销售费用', '', '', '', '', ''])
    sales_ws.append(['', '', '', '', '', '', '', '', ''])
    sales_ws.append(col_names)
    
    for _, row in sales_df.iterrows():
        sales_ws.append([
            row['日期'],
            row['凭证字'],
            row['凭证号'],
            row['摘要'],
            row['科目名称'],
            row['借方'],
            row['贷方'],
            row['余额'],
            row['部门']
        ])
    
    admin_ws = wb.create_sheet('5602 管理费用')
    
    admin_ws.append(['科目编码', 5602, '科目名称', '管理费用', '', '', '', '', ''])
    admin_ws.append(['', '', '', '', '', '', '', '', ''])
    admin_ws.append(col_names)
    
    for _, row in admin_df.iterrows():
        admin_ws.append([
            row['日期'],
            row['凭证字'],
            row['凭证号'],
            row['摘要'],
            row['科目名称'],
            row['借方'],
            row['贷方'],
            row['余额'],
            row['部门']
        ])
    
    wb.save(output_path)
    
    print("Test data generated successfully:", output_path)
    print("   - Sales expense records:", len(sales_df))
    print("   - Admin expense records:", len(admin_df))
    print("   - Total records:", len(sales_df) + len(admin_df))
    
    print("\nSales expense first 5 records:")
    print(sales_df.head().to_string())
    print("\nAdmin expense first 5 records:")
    print(admin_df.head().to_string())
    
    print("\nDepartment distribution:")
    all_depts = pd.concat([sales_df["部门"], admin_df["部门"]])
    print(all_depts.value_counts().to_string())

if __name__ == "__main__":
    output_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "财务测试数据_1000条.xlsx")
    
    np.random.seed(42)
    random.seed(42)
    
    sales_data, admin_data = generate_test_data(1000)
    save_to_excel_v2(sales_data, admin_data, output_file)
