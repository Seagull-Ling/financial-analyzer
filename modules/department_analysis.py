from typing import List, Dict, Any
import streamlit as st
import pandas as pd
from charts import create_department_rank_chart, create_department_treemap, create_department_subject_heatmap
from financial_analyzer import FinancialAnalyzer


def display_department_analysis(analyzer: FinancialAnalyzer) -> None:
    """显示部门费用排行分析页面"""
    st.markdown("## 🏢 部门费用排行分析")
    st.markdown("---")
    
    dept_summary = analyzer.get_department_summary()
    
    if len(dept_summary) == 0:
        st.warning("暂无部门数据。如果您的数据中没有部门字段，请检查Excel文件是否包含'部门'列。")
        st.info("""
        **关于部门字段：**
        - 本系统支持部门维度分析，但需要您的Excel数据中包含"部门"列
        - 您可以使用测试数据生成器创建包含部门字段的测试数据
        - 或者在您的原始数据中添加部门信息
        """)
        return
    
    dept_totals = dept_summary.groupby('部门')['总金额'].sum().reset_index()
    dept_totals = dept_totals.sort_values('总金额', ascending=False)
    
    total_amount = dept_totals['总金额'].sum()
    dept_count = len(dept_totals)
    top_dept = dept_totals.iloc[0]['部门'] if len(dept_totals) > 0 else '无'
    top_dept_amount = dept_totals.iloc[0]['总金额'] if len(dept_totals) > 0 else 0
    
    st.markdown("### 📊 部门概览")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("涉及部门数", f"{dept_count} 个")
    
    with col2:
        st.metric("部门总费用", f"¥{total_amount:,.0f}")
    
    with col3:
        st.metric("费用最高部门", top_dept)
    
    with col4:
        st.metric("最高部门金额", f"¥{top_dept_amount:,.0f}")
    
    st.markdown("---")
    
    st.markdown("### 📈 可视化分析")
    
    tab1, tab2, tab3 = st.tabs(["部门排行", "占比树状图", "部门-科目热力图"])
    
    with tab1:
        st.plotly_chart(create_department_rank_chart(analyzer), use_container_width=True)
        
        st.markdown("#### 📋 部门费用排行明细")
        
        dept_totals_with_ratio = dept_totals.copy()
        dept_totals_with_ratio['占比(%)'] = (dept_totals_with_ratio['总金额'] / total_amount * 100).round(1)
        dept_totals_with_ratio['排名'] = range(1, len(dept_totals_with_ratio) + 1)
        
        dept_totals_display = dept_totals_with_ratio.copy()
        dept_totals_display['总金额'] = dept_totals_display['总金额'].apply(lambda x: f'¥{x:,.0f}')
        
        st.dataframe(
            dept_totals_display[['排名', '部门', '总金额', '占比(%)']],
            use_container_width=True,
            hide_index=True
        )
    
    with tab2:
        st.plotly_chart(create_department_treemap(analyzer), use_container_width=True)
        
        st.markdown("#### 📊 树状图说明")
        st.info("""
        **树状图功能说明：**
        
        - **面积大小**：表示该部门的费用金额大小
        - **颜色深浅**：费用金额越高，颜色越深
        - **层次结构**：先按部门分组，再按费用大类（销售费用/管理费用）细分
        
        **交互操作：**
        - 点击某个部门可以放大查看该部门的详细构成
        - 双击空白处返回上一级
        - 鼠标悬停查看详细数据
        """)
    
    with tab3:
        st.plotly_chart(create_department_subject_heatmap(analyzer), use_container_width=True)
        
        st.markdown("#### 🔥 热力图说明")
        st.info("""
        **热力图功能说明：**
        
        - **行（Y轴）**：各部门
        - **列（X轴）**：各二级科目
        - **颜色深浅**：费用金额越高，颜色越深
        
        **分析价值：**
        - 快速识别哪个部门在哪个科目上花费最多
        - 发现部门间的费用结构差异
        - 定位高费用的"部门-科目"组合
        """)
    
    st.markdown("---")
    
    st.markdown("### 🔍 部门详细分析")
    
    unique_depts = dept_summary['部门'].unique().tolist()
    
    selected_dept = st.selectbox(
        "选择部门查看详情",
        unique_depts,
        index=0 if unique_depts else None
    )
    
    if selected_dept:
        dept_data = dept_summary[dept_summary['部门'] == selected_dept]
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown(f"#### 📊 {selected_dept} 费用构成")
            
            dept_pivot = dept_data.pivot(
                index='费用大类',
                values='总金额',
                columns=None
            ).reset_index()
            
            dept_pivot_display = dept_pivot.copy()
            dept_pivot_display['总金额'] = dept_pivot_display['总金额'].apply(lambda x: f'¥{x:,.0f}')
            
            st.dataframe(dept_pivot_display, use_container_width=True, hide_index=True)
        
        with col2:
            st.markdown(f"#### 📋 {selected_dept} 科目明细")
            
            dept_detail = dept_data[['费用大类', '总金额', '交易次数', '平均金额', '占比(%)']].copy()
            dept_detail['总金额'] = dept_detail['总金额'].apply(lambda x: f'¥{x:,.0f}')
            dept_detail['平均金额'] = dept_detail['平均金额'].apply(lambda x: f'¥{x:,.0f}')
            
            st.dataframe(dept_detail, use_container_width=True, hide_index=True)
        
        dept_total = dept_data['总金额'].sum()
        dept_ratio = dept_total / total_amount * 100 if total_amount > 0 else 0
        
        st.markdown(f"#### 💡 {selected_dept} 分析建议")
        
        if dept_ratio > 20:
            st.warning(f"""
            **该部门费用占比较高（{dept_ratio:.1f}%）**
            
            **关注要点：**
            - 该部门是费用重点管控对象
            - 建议审查主要费用科目的合理性
            - 对比历史数据看增长趋势
            - 评估投入产出效益
            """)
        elif dept_ratio > 10:
            st.info(f"""
            **该部门费用占比适中（{dept_ratio:.1f}%）**
            
            **关注要点：**
            - 保持现有管控水平
            - 定期审查费用结构
            - 关注异常波动
            """)
        else:
            st.success(f"""
            **该部门费用占比较低（{dept_ratio:.1f}%）**
            
            **关注要点：**
            - 费用控制良好
            - 可作为成本控制标杆
            - 关注是否影响业务开展
            """)
    
    st.markdown("---")
    
    st.markdown("### 📥 数据下载")
    
    csv_dept = dept_summary.to_csv(index=False, encoding='utf-8-sig')
    st.download_button(
        label="📥 下载部门费用分析数据",
        data=csv_dept,
        file_name='部门费用分析.csv',
        mime='text/csv'
    )
