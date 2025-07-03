import streamlit as st
import pandas as pd
from charts import create_subject_comparison_chart
from financial_analyzer import FinancialAnalyzer

def display_subject_comparison(analyzer: FinancialAnalyzer) -> None:
    """显示科目对比分析页面"""
    st.markdown("## 💰 管理销售费用对比分析")
    
    # 显示对比图表
    st.plotly_chart(create_subject_comparison_chart(analyzer), use_container_width=True)
    
    # 数据说明
    st.markdown("### 📝 数据说明")
    st.info("""
    **智能层叠柱状图功能说明：**
    
    🔵 **蓝色部分**：销售费用  
    🔴 **红色部分**：管理费用
    
    **智能排序优化：**
    - 占比较小的费用类型自动放在上方，便于观察
    - 占比较大的费用类型放在底部作为基础
    
    **占比显示规则：**
    - 占比 ≥ 5%：显示金额 + 占比百分数
    - 占比 < 5%：仅显示占比百分数（确保小占比清晰可见）
    
    **交互提示：** 将鼠标悬停在柱状图上可查看详细的金额和占比信息
    """)
    