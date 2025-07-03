from typing import Tuple
import streamlit as st
import pandas as pd
from charts import create_subject_category_pie_chart, create_detailed_subject_pie_chart
from financial_analyzer import FinancialAnalyzer

def display_composition_analysis(analyzer: FinancialAnalyzer) -> None:
    """显示费用构成分析页面"""
    st.markdown("## 🎯 费用构成分析")
    
    # 显示饼图分析
    col1, col2 = st.columns(2)
    
    with col1:
        st.plotly_chart(create_subject_category_pie_chart(analyzer), use_container_width=True)
    with col2:
        st.plotly_chart(create_detailed_subject_pie_chart(analyzer), use_container_width=True)
    
    # 构成分析详情
    summary: pd.DataFrame = analyzer.get_subject_summary()
    if len(summary) > 0:
        st.markdown("### 📊 构成分析详情")
        
        # 使用统一的过滤后总金额，确保占比计算一致性
        total_amount: float = analyzer.get_filtered_total_amount()
        
        # 按费用大类分析
        st.markdown("#### 费用大类构成")
        category_analysis: pd.DataFrame = summary.groupby('费用大类')['总金额'].agg(['sum', 'count']).round(2)
        category_analysis['占比(%)'] = (category_analysis['sum'] / total_amount * 100).round(1)
        category_analysis.columns = ['总金额', '科目数量', '占比(%)']
        
        st.dataframe(category_analysis, use_container_width=True)
        
        # 计算累计占比
        summary_sorted: pd.DataFrame = summary.sort_values('总金额', ascending=False).copy()
        summary_sorted['累计金额'] = summary_sorted['总金额'].cumsum()
        summary_sorted['累计占比(%)'] = (summary_sorted['累计金额'] / total_amount * 100).round(1)
        
        # 显示累计占比表
        st.markdown("#### 累计占比分析")
        st.dataframe(summary_sorted[['科目显示名称', '总金额', '占比(%)', '累计占比(%)']], use_container_width=True, hide_index=True)
        
        # 下载构成分析数据
        csv_composition: bytes = summary_sorted.to_csv(index=False).encode('utf-8-sig')
        st.download_button(
            label="📥 下载构成分析数据",
            data=csv_composition,
            file_name='费用构成分析.csv',
            mime='text/csv'
        )
    else:
        st.warning("暂无数据进行分析") 