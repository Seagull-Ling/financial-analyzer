from typing import Dict, List, Optional, Tuple, Any, Union
import pandas as pd
import streamlit as st
from datetime import datetime

# 月份中文映射
MONTH_MAPPING: Dict[int, str] = {
    1: '1月', 2: '2月', 3: '3月', 4: '4月', 5: '5月', 6: '6月',
    7: '7月', 8: '8月', 9: '9月', 10: '10月', 11: '11月', 12: '12月'
}

# 二级科目专业分析配置
SUBJECT_ANALYSIS_CONFIG: Dict[str, Dict[str, Union[str, float]]] = {
    # 销售费用类别
    '营销费': {
        'category': '销售投入',
        'benchmark_ratio': 0.08,  # 建议占总收入比例
        'description': '市场推广和品牌建设投入',
        'advice_high': '营销费用偏高，需评估投入产出比和营销效果',
        'advice_low': '营销投入较少，可考虑适当增加以提升市场份额',
        'advice_normal': '营销费用控制合理，保持现有投入水平'
    },
    '差旅费': {
        'category': '运营支出',
        'benchmark_ratio': 0.02,
        'description': '业务出差和客户拜访成本',
        'advice_high': '差旅费用较高，建议优化出差计划和标准',
        'advice_low': '差旅费用控制良好',
        'advice_normal': '差旅费用水平合理'
    },
    '业务招待费': {
        'category': '客户维护',
        'benchmark_ratio': 0.015,
        'description': '客户关系维护和商务接待',
        'advice_high': '招待费用偏高，需加强费用管控和审批',
        'advice_low': '招待费用控制严格',
        'advice_normal': '招待费用水平适中'
    },
    # 管理费用类别
    '办公费': {
        'category': '基础运营',
        'benchmark_ratio': 0.03,
        'description': '日常办公和行政管理支出',
        'advice_high': '办公费用偏高，可优化办公用品采购和使用',
        'advice_low': '办公费用控制良好',
        'advice_normal': '办公费用水平合理'
    },
    '管理人员职工薪酬': {
        'category': '人力成本',
        'benchmark_ratio': 0.15,
        'description': '管理层薪酬和福利支出',
        'advice_high': '管理人员薪酬成本较高，需关注人效比',
        'advice_low': '管理人员薪酬成本控制严格',
        'advice_normal': '管理人员薪酬水平合理'
    },
    '折旧费': {
        'category': '资产成本',
        'benchmark_ratio': 0.05,
        'description': '固定资产折旧摊销',
        'advice_high': '折旧费用较高，反映固定资产投入较大',
        'advice_low': '折旧费用较低，设备更新投入较少',
        'advice_normal': '折旧费用水平正常'
    }
}

class FinancialAnalyzer:
    """财务数据分析器"""
    
    def __init__(self, excel_path: str) -> None:
        self.excel_path: str = excel_path
        self.sales_expense_df: Optional[pd.DataFrame] = None
        self.admin_expense_df: Optional[pd.DataFrame] = None
        self.combined_df: Optional[pd.DataFrame] = None
        self.subject_analysis: Any = None  # pandas GroupBy对象
        self.total_expense: float = 0.0
    
    def load_data(self) -> bool:
        """加载Excel数据"""
        try:
            # 读取销售费用数据（跳过前2行表头）
            self.sales_expense_df = pd.read_excel(
                self.excel_path, 
                sheet_name='5601 销售费用', 
                skiprows=2
            )
            
            # 读取管理费用数据（跳过前2行表头）
            self.admin_expense_df = pd.read_excel(
                self.excel_path, 
                sheet_name='5602 管理费用', 
                skiprows=2
            )
            
            # 数据清洗和预处理
            self._clean_data()
            
            # 合并数据并进行二级科目分析
            self._prepare_subject_analysis()
            
            return True
            
        except Exception as e:
            st.error(f"数据加载失败: {e}")
            return False
    
    def _clean_data(self) -> None:
        """数据清洗和预处理"""
        for df, name in [(self.sales_expense_df, "销售费用"), (self.admin_expense_df, "管理费用")]:
            if df is not None:
                # 转换日期格式
                df['日期'] = pd.to_datetime(df['日期'], errors='coerce')
                
                # 确保数值列为数值类型
                numeric_columns: List[str] = ['借方', '贷方', '余额']
                for col in numeric_columns:
                    df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
                
                # 移除空行
                df.dropna(subset=['日期'], inplace=True)
                
                # 添加月份和年份列用于分析
                df['年月'] = df['日期'].dt.to_period('M')
                df['月份'] = df['日期'].dt.month
                df['年份'] = df['日期'].dt.year
                df['月份中文'] = df['月份'].map(MONTH_MAPPING)
                
                # 处理部门字段（如果不存在则填充默认值）
                if '部门' not in df.columns:
                    df['部门'] = '未分配'
                else:
                    df['部门'] = df['部门'].fillna('未分配').astype(str)
                
                # 解析科目名称层级
                self._parse_subject_hierarchy(df)
    
    def _parse_subject_hierarchy(self, df: pd.DataFrame) -> None:
        """解析科目名称层级结构"""
        df['科目层级'] = df['科目名称'].str.split('-')
        df['一级科目'] = df['科目层级'].apply(lambda x: x[0].strip() if len(x) > 0 else '')
        df['二级科目'] = df['科目层级'].apply(lambda x: x[1].strip() if len(x) > 1 else '')
        df['三级科目'] = df['科目层级'].apply(lambda x: x[2].strip() if len(x) > 2 else '')
        
        # 标准化二级科目名称
        df['二级科目标准'] = df['二级科目'].apply(self._standardize_subject_name)
        
        # 标准化三级科目名称
        df['三级科目标准'] = df['三级科目'].apply(lambda x: x if x and x.strip() != '' else '其他')
    
    def _standardize_subject_name(self, subject_name: str) -> str:
        """标准化科目名称"""
        # 移除常见的前缀和后缀
        standardized: str = subject_name.replace('费用', '').replace('支出', '').replace('成本', '')
        
        # 处理特殊情况
        if '薪酬' in standardized or '工资' in standardized:
            return '管理人员职工薪酬'
        elif '营销' in standardized or '推广' in standardized or '广告' in standardized:
            return '营销费'
        elif '办公' in standardized:
            return '办公费'
        elif '差旅' in standardized:
            return '差旅费'
        elif '招待' in standardized:
            return '业务招待费'
        elif '折旧' in standardized:
            return '折旧费'
        
        return standardized
    
    def _prepare_subject_analysis(self) -> None:
        """准备二级科目分析数据"""
        # 合并销售和管理费用数据
        sales_copy: pd.DataFrame = self.sales_expense_df.copy() if self.sales_expense_df is not None else pd.DataFrame()
        admin_copy: pd.DataFrame = self.admin_expense_df.copy() if self.admin_expense_df is not None else pd.DataFrame()
        
        # 确保即使是空DataFrame也有费用大类字段
        if not sales_copy.empty:
            sales_copy['费用大类'] = '销售费用'
        else:
            sales_copy = pd.DataFrame(columns=['费用大类'])
            
        if not admin_copy.empty:
            admin_copy['费用大类'] = '管理费用'
        else:
            admin_copy = pd.DataFrame(columns=['费用大类'])
        
        # 合并数据
        all_data: List[pd.DataFrame] = []
        if not sales_copy.empty:
            all_data.append(sales_copy)
        if not admin_copy.empty:
            all_data.append(admin_copy)
            
        if all_data:
            self.combined_df = pd.concat(all_data, ignore_index=True)
            
            # 确保费用大类字段存在
            if '费用大类' not in self.combined_df.columns:
                self.combined_df['费用大类'] = '未分类'
            
            # 按二级科目汇总分析
            try:
                self.subject_analysis = self.combined_df.groupby(['二级科目标准', '费用大类'])['借方'].agg([
                    'sum', 'count', 'mean', 'std'
                ]).round(2)
            except Exception as e:
                st.warning(f"科目分析数据准备异常：{e}")
                self.subject_analysis = None
            
            # 计算总金额用于占比分析
            self.total_expense = self.combined_df['借方'].sum()
        else:
            # 如果没有数据，创建空的combined_df但包含必要的列
            self.combined_df = pd.DataFrame(columns=[
                '日期', '科目名称', '二级科目标准', '三级科目', '借方', '费用大类', 
                '月份中文', '年月', '月份', '年份'
            ])
            self.subject_analysis = None
            self.total_expense = 0.0
    
    def get_subject_summary(self) -> pd.DataFrame:
        """获取二级科目汇总数据（按科目和费用大类分别聚合）"""
        filtered_df = self.get_filtered_data_for_analysis()
        
        if len(filtered_df) == 0:
            return pd.DataFrame()
        
        # 按二级科目标准和费用大类分别聚合，避免合并不同大类的同名科目
        summary: pd.DataFrame = filtered_df.groupby(['二级科目标准', '费用大类']).agg({
            '借方': ['sum', 'count', 'mean']
        }).round(2)
        
        summary.columns = ['总金额', '交易次数', '平均金额']
        summary = summary.reset_index()
        
        # 重新计算占比（基于过滤后的数据）
        filtered_total: float = filtered_df['借方'].sum()
        summary['占比(%)'] = (summary['总金额'] / filtered_total * 100).round(1)
        
        # 创建组合科目名称便于显示（销售费用-办公费、管理费用-办公费）
        summary['科目显示名称'] = summary['费用大类'] + '-' + summary['二级科目标准']
        
        return summary.sort_values('总金额', ascending=False)
    
    def get_third_level_summary(self) -> pd.DataFrame:
        """获取三级科目明细数据（不聚合，返回所有明细记录）"""
        filtered_df = self.get_filtered_data_for_analysis()
        
        # 进一步过滤：只包含有三级科目的数据
        filtered_df = filtered_df[
            (filtered_df['三级科目'] != '') &
            (filtered_df['三级科目'] != filtered_df['二级科目标准'])
        ]
        
        if len(filtered_df) == 0:
            return pd.DataFrame()
        
        # 直接返回明细数据，不进行聚合
        # 选择需要的列并重命名
        summary: pd.DataFrame = filtered_df[['三级科目', '摘要', '借方', '二级科目标准', '日期']].copy()
        summary.columns = ['三级科目', '摘要', '金额', '二级科目', '日期']
        
        # 按金额从大到小排序
        summary = summary.sort_values('金额', ascending=False)
        
        # 重新排列列顺序，保留日期信息
        summary = summary[['三级科目', '摘要', '金额', '二级科目', '日期']]
        
        return summary
    
    def get_third_level_aggregated_summary(self) -> pd.DataFrame:
        """获取三级科目聚合数据（按三级科目聚合，并计算相对于其二级科目的占比）"""
        filtered_df = self.get_filtered_data_for_analysis()
        
        # 进一步过滤：只包含有三级科目的数据
        filtered_df = filtered_df[
            (filtered_df['三级科目'] != '') &
            (filtered_df['三级科目'] != filtered_df['二级科目标准'])
        ]
        
        if len(filtered_df) == 0:
            return pd.DataFrame()
        
        # 按三级科目和二级科目聚合
        aggregated = filtered_df.groupby(['三级科目', '二级科目标准', '费用大类']).agg({
            '借方': ['sum', 'count']
        }).round(2)
        
        aggregated.columns = ['总金额', '交易次数']
        aggregated = aggregated.reset_index()
        
        # 计算每个二级科目的总金额
        second_level_totals = filtered_df.groupby(['二级科目标准', '费用大类'])['借方'].sum()
        
        # 为每行添加其所属二级科目的总金额，用于计算占比
        aggregated['二级科目总金额'] = aggregated.apply(
            lambda row: second_level_totals.get((row['二级科目标准'], row['费用大类']), 0), 
            axis=1
        )
        
        # 计算相对于二级科目的占比
        aggregated['占比(%)'] = (aggregated['总金额'] / aggregated['二级科目总金额'] * 100).round(1)
        
        # 创建显示名称
        aggregated['科目显示名称'] = aggregated['费用大类'] + '-' + aggregated['二级科目标准'] + '-' + aggregated['三级科目']
        
        # 选择最终要显示的列
        result = aggregated[['三级科目', '二级科目标准', '费用大类', '总金额', '占比(%)', '交易次数', '科目显示名称']].copy()
        
        return result.sort_values(['二级科目标准', '总金额'], ascending=[True, False])
    
    def get_professional_analysis(self, subject_name: str, amount: float, total_expense: float) -> Dict[str, Union[str, float]]:
        """获取专业财务分析建议"""
        config: Dict[str, Union[str, float]] = SUBJECT_ANALYSIS_CONFIG.get(subject_name, {})
        if not config:
            return {
                'category': '其他费用',
                'description': f'{subject_name}相关支出',
                'advice': '建议定期审核此类费用的必要性和合理性',
                'status': '待分析'
            }
        
        ratio: float = amount / total_expense if total_expense > 0 else 0
        benchmark: float = float(config.get('benchmark_ratio', 0.03))
        
        if ratio > benchmark * 1.5:
            status: str = '偏高'
            advice: str = str(config.get('advice_high', '费用偏高，需要关注'))
        elif ratio < benchmark * 0.5:
            status = '偏低'
            advice = str(config.get('advice_low', '费用控制良好'))
        else:
            status = '正常'
            advice = str(config.get('advice_normal', '费用水平合理'))
        
        return {
            'category': config.get('category', '其他'),
            'description': config.get('description', ''),
            'advice': advice,
            'status': status,
            'ratio': ratio,
            'benchmark': benchmark
        }
    
    def get_date_range(self) -> Dict[str, pd.Timestamp]:
        """获取数据日期范围"""
        if self.combined_df is None or len(self.combined_df) == 0:
            return {'start': pd.Timestamp.now(), 'end': pd.Timestamp.now()}
        
        return {
            'start': self.combined_df['日期'].min(),
            'end': self.combined_df['日期'].max()
        }
    
    def get_filtered_data(self, category: Optional[str] = None, subject: Optional[str] = None) -> pd.DataFrame:
        """获取筛选后的数据"""
        if self.combined_df is None:
            return pd.DataFrame()
        
        filtered_df: pd.DataFrame = self.combined_df.copy()
        
        if category and category != '全部':
            filtered_df = filtered_df[filtered_df['费用大类'] == category]
        
        if subject and subject != '全部':
            filtered_df = filtered_df[filtered_df['二级科目标准'] == subject]
        
        return filtered_df
    
    def get_filtered_data_for_analysis(self) -> pd.DataFrame:
        """获取用于分析的过滤后数据（统一的过滤逻辑）"""
        if self.combined_df is None or len(self.combined_df) == 0:
            return pd.DataFrame()
        
        return self.combined_df[
            # 排除明确的一级科目总计
            (~self.combined_df['二级科目标准'].isin(['销售费用', '管理费用'])) &
            # 排除二级科目标准为空字符串的行（通常是合计行）
            (self.combined_df['二级科目标准'].str.strip() != '') &
            # 排除二级科目标准为空值的行
            (self.combined_df['二级科目标准'].notna()) &
            # 排除包含合计关键词的行
            (~self.combined_df['二级科目标准'].str.contains('合计|小计|总计|汇总|总额', na=False)) &
            # 排除二级科目为空的行（只有一级科目的数据）
            (self.combined_df['二级科目'].str.strip() != '') &
            (self.combined_df['二级科目'].notna()) &
            # 排除科目名称中不包含"-"分隔符的行（一级科目总计）
            (self.combined_df['科目名称'].str.contains('-', na=False)) &
            # 排除二级科目与一级科目相同的行（表示这是一级科目的合计）
            (self.combined_df['二级科目'] != self.combined_df['一级科目'])
        ]
    
    def get_filtered_total_amount(self) -> float:
        """获取过滤后数据的总金额"""
        filtered_df = self.get_filtered_data_for_analysis()
        return filtered_df['借方'].sum() if len(filtered_df) > 0 else 0.0

    def get_stats(self) -> Dict[str, Union[int, float]]:
        """获取基础统计数据"""
        filtered_df = self.get_filtered_data_for_analysis()
        
        return {
            'total_amount': filtered_df['借方'].sum() if len(filtered_df) > 0 else 0,
            'total_transactions': len(filtered_df) if len(filtered_df) > 0 else 0,
            'unique_subjects': len(filtered_df['二级科目标准'].unique()) if len(filtered_df) > 0 else 0,
            'avg_transaction': filtered_df['借方'].mean() if len(filtered_df) > 0 else 0
        } 

    def get_department_summary(self) -> pd.DataFrame:
        """获取部门汇总数据"""
        filtered_df = self.get_filtered_data_for_analysis()
        
        if len(filtered_df) == 0 or '部门' not in filtered_df.columns:
            return pd.DataFrame()
        
        summary: pd.DataFrame = filtered_df.groupby(['部门', '费用大类']).agg({
            '借方': ['sum', 'count', 'mean']
        }).round(2)
        
        summary.columns = ['总金额', '交易次数', '平均金额']
        summary = summary.reset_index()
        
        filtered_total: float = filtered_df['借方'].sum()
        summary['占比(%)'] = (summary['总金额'] / filtered_total * 100).round(1)
        
        return summary.sort_values('总金额', ascending=False)

    def get_department_subject_heatmap_data(self) -> pd.DataFrame:
        """获取部门-科目热力图数据"""
        filtered_df = self.get_filtered_data_for_analysis()
        
        if len(filtered_df) == 0 or '部门' not in filtered_df.columns:
            return pd.DataFrame()
        
        pivot_data: pd.DataFrame = filtered_df.pivot_table(
            index='部门',
            columns='二级科目标准',
            values='借方',
            aggfunc='sum',
            fill_value=0
        ).round(2)
        
        return pivot_data

    def get_monthly_category_data(self) -> pd.DataFrame:
        """获取月度费用分类数据（销售费用 vs 管理费用）"""
        filtered_df = self.get_filtered_data_for_analysis()
        
        if len(filtered_df) == 0:
            return pd.DataFrame()
        
        monthly_data: pd.DataFrame = filtered_df.groupby(['月份中文', '费用大类'])['借方'].sum().reset_index()
        
        month_order: List[str] = ['1月', '2月', '3月', '4月', '5月', '6月', 
                      '7月', '8月', '9月', '10月', '11月', '12月']
        
        monthly_data['月份中文'] = pd.Categorical(
            monthly_data['月份中文'], 
            categories=month_order, 
            ordered=True
        )
        
        return monthly_data.sort_values('月份中文')

    def get_category_totals(self) -> Dict[str, float]:
        """获取销售费用和管理费用的总金额"""
        filtered_df = self.get_filtered_data_for_analysis()
        
        if len(filtered_df) == 0:
            return {'销售费用': 0.0, '管理费用': 0.0}
        
        totals: Dict[str, float] = {}
        if '费用大类' in filtered_df.columns:
            category_totals = filtered_df.groupby('费用大类')['借方'].sum()
            totals['销售费用'] = float(category_totals.get('销售费用', 0.0))
            totals['管理费用'] = float(category_totals.get('管理费用', 0.0))
        else:
            totals['销售费用'] = 0.0
            totals['管理费用'] = float(filtered_df['借方'].sum())
        
        return totals

    def get_monthly_trend_for_prediction(self) -> pd.DataFrame:
        """获取用于趋势预测的月度数据"""
        filtered_df = self.get_filtered_data_for_analysis()
        filtered_df = filtered_df[filtered_df['借方'] > 0]
        
        if len(filtered_df) == 0:
            return pd.DataFrame()
        
        monthly_total: pd.DataFrame = filtered_df.groupby('月份中文')['借方'].agg(['sum', 'count', 'mean']).reset_index()
        monthly_total.columns = ['月份', '总金额', '交易次数', '平均金额']
        
        month_order: List[str] = ['1月', '2月', '3月', '4月', '5月', '6月', 
                      '7月', '8月', '9月', '10月', '11月', '12月']
        
        monthly_total['月份'] = pd.Categorical(
            monthly_total['月份'], 
            categories=month_order, 
            ordered=True
        )
        
        monthly_total['月份数值'] = monthly_total['月份'].apply(lambda x: month_order.index(x) + 1)
        
        return monthly_total.sort_values('月份数值')

    def get_all_records_for_anomaly(self) -> pd.DataFrame:
        """获取用于异常检测的所有记录"""
        filtered_df = self.get_filtered_data_for_analysis()
        
        if len(filtered_df) == 0:
            return pd.DataFrame()
        
        return filtered_df[
            ['日期', '科目名称', '二级科目标准', '三级科目', '借方', '费用大类', '部门', '月份中文', '年份']
        ].copy()