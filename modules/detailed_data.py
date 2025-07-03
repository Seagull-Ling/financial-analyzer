from typing import List, Tuple, Dict, Any
from datetime import date
import streamlit as st
import pandas as pd
from financial_analyzer import FinancialAnalyzer

def display_detailed_data(analyzer: FinancialAnalyzer) -> None:
    """显示详细数据查看页面"""
    st.markdown("## 📋 详细数据查看")
    
    # 二级科目汇总数据
    st.markdown("### 二级科目汇总")
    summary: pd.DataFrame = analyzer.get_subject_summary()
    if len(summary) > 0:
        st.dataframe(summary, use_container_width=True)
        
        # 下载汇总数据
        csv_summary: bytes = summary.to_csv(index=False).encode('utf-8-sig')
        st.download_button(
            label="📥 下载二级科目汇总数据",
            data=csv_summary,
            file_name='二级科目汇总.csv',
            mime='text/csv'
        )
    else:
        st.warning("暂无汇总数据")
    
    # 原始明细数据
    if analyzer.combined_df is not None and len(analyzer.combined_df) > 0:
        st.markdown("### 原始明细数据")
        
        # 添加筛选功能
        st.markdown("#### 数据筛选")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            # 安全获取费用大类选项
            try:
                if '费用大类' in analyzer.combined_df.columns:
                    category_options: List[str] = ['全部'] + list(analyzer.combined_df['费用大类'].unique())
                else:
                    category_options: List[str] = ['全部']
            except Exception as e:
                category_options: List[str] = ['全部']
                st.warning(f"费用大类数据获取异常: {e}")
                
            selected_category: str = st.selectbox(
                "选择费用大类",
                category_options
            )
        
        with col2:
            # 过滤后的二级科目选项（排除一级科目总计）
            filtered_subjects: List[str] = analyzer.combined_df[
                ~analyzer.combined_df['二级科目标准'].isin(['销售费用', '管理费用'])
            ]['二级科目标准'].unique().tolist()
            subject_options: List[str] = ['全部'] + filtered_subjects
            selected_subject: str = st.selectbox(
                "选择二级科目",
                subject_options
            )
        
        with col3:
            # 日期范围筛选
            date_range: Dict[str, Any] = analyzer.get_date_range()
            selected_date_range: Tuple[date, ...] = st.date_input(
                "选择日期范围",
                value=(date_range['start'].date(), date_range['end'].date()),
                min_value=date_range['start'].date(),
                max_value=date_range['end'].date()
            )
        
        # 数据筛选
        filtered_df: pd.DataFrame = analyzer.combined_df.copy()
        
        if selected_category != '全部' and '费用大类' in filtered_df.columns:
            filtered_df = filtered_df[filtered_df['费用大类'] == selected_category]
            
        if selected_subject != '全部':
            filtered_df = filtered_df[filtered_df['二级科目标准'] == selected_subject]
        
        # 日期筛选
        if len(selected_date_range) == 2:
            start_date: date
            end_date: date
            start_date, end_date = selected_date_range
            filtered_df = filtered_df[
                (filtered_df['日期'].dt.date >= start_date) & 
                (filtered_df['日期'].dt.date <= end_date)
            ]
        
        # 显示筛选结果统计
        st.markdown("#### 筛选结果统计")
        col1, col2, col3, col4 = st.columns(4)
        
        if len(filtered_df) > 0:
            with col1:
                st.metric("筛选记录数", f"{len(filtered_df):,}")
            with col2:
                st.metric("筛选总金额", f"¥{filtered_df['借方'].sum():,.0f}")
            with col3:
                st.metric("平均金额", f"¥{filtered_df['借方'].mean():,.0f}")
            with col4:
                st.metric("涉及科目数", f"{len(filtered_df['二级科目标准'].unique())}")
        
        # 显示筛选后的数据
        st.markdown("#### 明细记录")
        if len(filtered_df) > 0:
            # 选择显示的列
            column_options: List[str] = filtered_df.columns.tolist()
            default_columns: List[str] = ['日期', '科目名称', '二级科目标准', '借方', '费用大类', '月份中文']
            display_columns: List[str] = st.multiselect(
                "选择显示列",
                options=column_options,
                default=default_columns
            )
            
            if display_columns:
                display_df: pd.DataFrame = filtered_df[display_columns].copy()
                st.dataframe(display_df, use_container_width=True)
                
                # 分页显示（如果数据量大）
                if len(display_df) > 1000:
                    st.info(f"数据量较大（{len(display_df)}条），建议使用筛选功能或下载完整数据")
                
                # 下载筛选后的数据
                csv_filtered: bytes = display_df.to_csv(index=False).encode('utf-8-sig')
                st.download_button(
                    label="📥 下载筛选后的明细数据",
                    data=csv_filtered,
                    file_name='筛选明细数据.csv',
                    mime='text/csv'
                )
            else:
                st.warning("请至少选择一个显示列")
        else:
            st.warning("根据当前筛选条件，没有找到匹配的数据")
    else:
        st.warning("暂无明细数据") 