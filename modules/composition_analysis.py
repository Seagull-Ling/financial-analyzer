from typing import Tuple
import streamlit as st
import pandas as pd
from charts import create_subject_category_pie_chart, create_detailed_subject_pie_chart
from financial_analyzer import FinancialAnalyzer

def display_composition_analysis(analyzer: FinancialAnalyzer) -> None:
    """显示费用构成分析页面"""
    st.markdown("## 🎯 费用构成分析")
    
    # 添加月度筛选器
    st.markdown("### 📅 筛选条件")
    col1, col2, col3 = st.columns([2, 2, 2])
    
    with col1:
        # 获取可用月份
        if analyzer.combined_df is not None and len(analyzer.combined_df) > 0:
            available_months = sorted(analyzer.combined_df['月份中文'].unique().tolist(), 
                                    key=lambda x: ['1月', '2月', '3月', '4月', '5月', '6月', 
                                                  '7月', '8月', '9月', '10月', '11月', '12月'].index(x))
            month_options = ['全部月份'] + available_months
        else:
            month_options = ['全部月份']
            
        selected_month = st.selectbox(
            "选择月份",
            month_options,
            help="选择特定月份查看该月的费用构成"
        )
    
    with col2:
        st.markdown("")  # 占位，保持布局平衡
    
    with col3:
        if selected_month != '全部月份':
            st.info(f"🔍 当前筛选：{selected_month}")
        else:
            st.info("📊 显示：全年数据")
    
    # 显示饼图分析
    col1, col2 = st.columns(2)
    
    with col1:
        st.plotly_chart(create_subject_category_pie_chart(analyzer, selected_month), use_container_width=True)
    with col2:
        st.plotly_chart(create_detailed_subject_pie_chart(analyzer, selected_month), use_container_width=True)
    
    # 构成分析详情
    if selected_month == '全部月份':
        summary: pd.DataFrame = analyzer.get_subject_summary()
        total_amount: float = analyzer.get_filtered_total_amount()
        detail_title = "### 📊 构成分析详情（全年数据）"
    else:
        # 获取指定月份的数据
        if analyzer.combined_df is not None and len(analyzer.combined_df) > 0:
            filtered_df = analyzer.get_filtered_data_for_analysis()
            monthly_df = filtered_df[filtered_df['月份中文'] == selected_month]
            
            if len(monthly_df) > 0 and '费用大类' in monthly_df.columns:
                summary = monthly_df.groupby(['二级科目标准', '费用大类']).agg({
                    '借方': ['sum', 'count', 'mean']
                }).round(2)
                summary.columns = ['总金额', '交易次数', '平均金额']
                summary = summary.reset_index()
                
                total_amount = summary['总金额'].sum()
                summary['占比(%)'] = (summary['总金额'] / total_amount * 100).round(1)
                summary['科目显示名称'] = summary['费用大类'] + '-' + summary['二级科目标准']
                summary = summary.sort_values('总金额', ascending=False)
            else:
                summary = pd.DataFrame()
                total_amount = 0.0
        else:
            summary = pd.DataFrame()
            total_amount = 0.0
        
        detail_title = f"### 📊 构成分析详情（{selected_month}）"
    
    if len(summary) > 0:
        st.markdown(detail_title)
        
        # 按费用大类分析
        st.markdown("#### 费用大类构成")
        if '费用大类' in summary.columns:
            try:
                category_analysis: pd.DataFrame = summary.groupby('费用大类')['总金额'].agg(['sum', 'count']).round(2)
                category_analysis['占比(%)'] = (category_analysis['sum'] / total_amount * 100).round(1)
                category_analysis.columns = ['总金额', '科目数量', '占比(%)']
                st.dataframe(category_analysis, use_container_width=True)
            except Exception as e:
                st.warning(f"费用大类分析数据处理异常: {e}")
        else:
            st.warning("数据中缺少费用大类信息，无法进行分类分析")
        
        # 计算累计占比
        summary_sorted: pd.DataFrame = summary.sort_values('总金额', ascending=False).copy()
        summary_sorted['累计金额'] = summary_sorted['总金额'].cumsum()
        summary_sorted['累计占比(%)'] = (summary_sorted['累计金额'] / total_amount * 100).round(1)
        
        # 显示累计占比表
        st.markdown("#### 累计占比分析")
        st.dataframe(summary_sorted[['科目显示名称', '总金额', '占比(%)', '累计占比(%)']], use_container_width=True, hide_index=True)
        
        # 下载构成分析数据
        csv_composition: bytes = summary_sorted.to_csv(index=False).encode('utf-8-sig')
        download_filename = f'费用构成分析_{selected_month}.csv' if selected_month != '全部月份' else '费用构成分析_全年数据.csv'
        st.download_button(
            label="📥 下载构成分析数据",
            data=csv_composition,
            file_name=download_filename,
            mime='text/csv'
        )
    else:
        if selected_month != '全部月份':
            st.warning(f"📅 {selected_month}暂无数据可供分析，请选择其他月份或查看全年数据。")
        else:
            st.warning("暂无数据进行分析") 