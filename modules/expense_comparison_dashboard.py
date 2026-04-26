from typing import Dict, Any
import streamlit as st
import pandas as pd
from charts import create_monthly_comparison_chart, create_category_donut_chart
from financial_analyzer import FinancialAnalyzer


def calculate_growth_rates(analyzer: FinancialAnalyzer) -> Dict[str, Any]:
    """计算同比和环比增长率"""
    monthly_data = analyzer.get_monthly_trend_for_prediction()
    
    if len(monthly_data) < 2:
        return {
            'mom_rate': 0.0,
            'mom_status': '数据不足',
            'yoy_rate': 0.0,
            'yoy_status': '数据不足'
        }
    
    monthly_data = monthly_data.sort_values('月份数值')
    
    current_amount = monthly_data['总金额'].iloc[-1]
    previous_amount = monthly_data['总金额'].iloc[-2]
    
    if previous_amount > 0:
        mom_rate = (current_amount - previous_amount) / previous_amount * 100
    else:
        mom_rate = 0.0
    
    if len(monthly_data) >= 12:
        same_period_last_year = monthly_data['总金额'].iloc[-13] if len(monthly_data) > 12 else monthly_data['总金额'].iloc[0]
        if same_period_last_year > 0:
            yoy_rate = (current_amount - same_period_last_year) / same_period_last_year * 100
        else:
            yoy_rate = 0.0
        yoy_available = True
    else:
        yoy_rate = 0.0
        yoy_available = False
    
    if mom_rate > 10:
        mom_status = '增长较快'
    elif mom_rate > 0:
        mom_status = '小幅增长'
    elif mom_rate > -10:
        mom_status = '小幅下降'
    else:
        mom_status = '下降明显'
    
    return {
        'mom_rate': mom_rate,
        'mom_status': mom_status,
        'yoy_rate': yoy_rate,
        'yoy_available': yoy_available
    }


def display_expense_comparison_dashboard(analyzer: FinancialAnalyzer) -> None:
    """显示费用对比分析仪表盘页面"""
    st.markdown("## 📊 费用对比分析仪表盘")
    st.markdown("---")
    
    category_totals = analyzer.get_category_totals()
    sales_total = category_totals.get('销售费用', 0.0)
    admin_total = category_totals.get('管理费用', 0.0)
    total_expense = sales_total + admin_total
    
    growth_rates = calculate_growth_rates(analyzer)
    
    st.markdown("### 📈 关键指标概览")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "总费用",
            f"¥{total_expense:,.0f}",
            delta=f"{growth_rates['mom_rate']:+.1f}% 环比"
        )
    
    with col2:
        sales_ratio = sales_total / total_expense * 100 if total_expense > 0 else 0
        st.metric(
            "销售费用总额",
            f"¥{sales_total:,.0f}",
            delta=f"占比 {sales_ratio:.1f}%"
        )
    
    with col3:
        admin_ratio = admin_total / total_expense * 100 if total_expense > 0 else 0
        st.metric(
            "管理费用总额",
            f"¥{admin_total:,.0f}",
            delta=f"占比 {admin_ratio:.1f}%"
        )
    
    with col4:
        if growth_rates['yoy_available']:
            st.metric(
                "同比增长率",
                f"{growth_rates['yoy_rate']:+.1f}%",
                delta=growth_rates['mom_status']
            )
        else:
            st.metric(
                "环比变化",
                f"{growth_rates['mom_rate']:+.1f}%",
                delta=growth_rates['mom_status']
            )
    
    st.markdown("---")
    
    st.markdown("### 📊 可视化分析")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.plotly_chart(create_monthly_comparison_chart(analyzer), use_container_width=True)
    
    with col2:
        st.plotly_chart(create_category_donut_chart(analyzer), use_container_width=True)
    
    st.markdown("---")
    
    st.markdown("### 📋 费用差异分析")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("#### 🔵 销售费用分析")
        if sales_total > 0 and admin_total > 0:
            difference = sales_total - admin_total
            if difference > 0:
                st.info(f"""
                **销售费用高于管理费用**
                
                - 差额：¥{abs(difference):,.0f}
                - 销售费用占比：{sales_total/total_expense*100:.1f}%
                
                **建议：**
                - 评估销售投入产出比
                - 检查营销费用效果
                - 优化销售费用结构
                """)
            else:
                st.warning(f"""
                **销售费用低于管理费用**
                
                - 差额：¥{abs(difference):,.0f}
                - 销售费用占比：{sales_total/total_expense*100:.1f}%
                
                **建议：**
                - 评估市场投入是否充足
                - 考虑增加营销力度
                - 对比行业平均水平
                """)
        else:
            st.info("数据不足，无法进行对比分析")
    
    with col2:
        st.markdown("#### 🔴 管理费用分析")
        if admin_total > 0:
            admin_ratio = admin_total / total_expense * 100 if total_expense > 0 else 0
            
            if admin_ratio > 60:
                st.error(f"""
                **管理费用占比较高**
                
                - 管理费用占比：{admin_ratio:.1f}%
                - 金额：¥{admin_total:,.0f}
                
                **风险提示：**
                - 运营效率可能偏低
                - 建议优化行政管理流程
                - 审查办公费用合理性
                """)
            elif admin_ratio > 40:
                st.warning(f"""
                **管理费用占比适中**
                
                - 管理费用占比：{admin_ratio:.1f}%
                - 金额：¥{admin_total:,.0f}
                
                **建议：**
                - 保持现有管控水平
                - 定期审查管理费用
                - 关注成本优化机会
                """)
            else:
                st.success(f"""
                **管理费用控制良好**
                
                - 管理费用占比：{admin_ratio:.1f}%
                - 金额：¥{admin_total:,.0f}
                
                **评价：**
                - 管理效率较高
                - 成本控制得当
                - 可持续保持
                """)
        else:
            st.info("暂无管理费用数据")
    
    with col3:
        st.markdown("#### 📈 趋势判断")
        monthly_data = analyzer.get_monthly_trend_for_prediction()
        
        if len(monthly_data) >= 3:
            monthly_data = monthly_data.sort_values('月份数值')
            recent_3_months = monthly_data.tail(3)
            trend_amounts = recent_3_months['总金额'].tolist()
            
            if trend_amounts[0] < trend_amounts[1] < trend_amounts[2]:
                st.warning("""
                **近期费用呈上升趋势**
                
                **特征：**
                - 连续3个月增长
                - 需要关注增长原因
                
                **建议：**
                - 分析增长科目
                - 检查预算执行
                - 制定控制措施
                """)
            elif trend_amounts[0] > trend_amounts[1] > trend_amounts[2]:
                st.success("""
                **近期费用呈下降趋势**
                
                **特征：**
                - 连续3个月下降
                - 成本控制有效
                
                **评价：**
                - 费用管控良好
                - 可持续优化
                - 关注质量影响
                """)
            else:
                st.info("""
                **近期费用波动平稳**
                
                **特征：**
                - 无明显持续趋势
                - 费用相对稳定
                
                **建议：**
                - 保持监控
                - 关注异常波动
                - 定期分析
                """)
        else:
            st.info("数据不足，无法判断趋势")
    
    st.markdown("---")
    
    st.markdown("### 📅 月度明细数据")
    
    monthly_category_data = analyzer.get_monthly_category_data()
    
    if len(monthly_category_data) > 0:
        monthly_pivot = monthly_category_data.pivot(
            index='月份中文',
            columns='费用大类',
            values='借方'
        ).fillna(0).round(2)
        
        month_order = ['1月', '2月', '3月', '4月', '5月', '6月', 
                       '7月', '8月', '9月', '10月', '11月', '12月']
        
        monthly_pivot = monthly_pivot.reindex([m for m in month_order if m in monthly_pivot.index])
        
        if '销售费用' not in monthly_pivot.columns:
            monthly_pivot['销售费用'] = 0
        if '管理费用' not in monthly_pivot.columns:
            monthly_pivot['管理费用'] = 0
        
        monthly_pivot['总计'] = monthly_pivot['销售费用'] + monthly_pivot['管理费用']
        
        monthly_pivot_display = monthly_pivot.copy()
        for col in ['销售费用', '管理费用', '总计']:
            if col in monthly_pivot_display.columns:
                monthly_pivot_display[col] = monthly_pivot_display[col].apply(lambda x: f'¥{x:,.0f}')
        
        st.dataframe(monthly_pivot_display, use_container_width=True)
        
        csv_monthly = monthly_pivot.to_csv(index=True, encoding='utf-8-sig')
        st.download_button(
            label="📥 下载月度对比数据",
            data=csv_monthly,
            file_name='月度费用对比.csv',
            mime='text/csv'
        )
    else:
        st.warning("暂无月度明细数据")
