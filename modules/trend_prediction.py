from typing import Dict, Any, List
import streamlit as st
import pandas as pd
import numpy as np
from charts import create_trend_prediction_chart, create_seasonality_chart
from financial_analyzer import FinancialAnalyzer


def calculate_prediction_metrics(analyzer: FinancialAnalyzer, forecast_months: int = 3) -> Dict[str, Any]:
    """计算预测指标"""
    monthly_data = analyzer.get_monthly_trend_for_prediction()
    
    if len(monthly_data) < 2:
        return {
            'error': '数据不足，无法进行预测（至少需要2个月数据）'
        }
    
    x_vals = monthly_data['月份数值'].tolist()
    y_vals = monthly_data['总金额'].tolist()
    
    n = len(x_vals)
    sum_x = sum(x_vals)
    sum_y = sum(y_vals)
    sum_xy = sum(x * y for x, y in zip(x_vals, y_vals))
    sum_x2 = sum(x * x for x in x_vals)
    
    denominator = n * sum_x2 - sum_x * sum_x
    if denominator != 0:
        slope = (n * sum_xy - sum_x * sum_y) / denominator
        intercept = (sum_y - slope * sum_x) / n
    else:
        slope = 0
        intercept = sum_y / n if n > 0 else 0
    
    residuals = [y - (slope * x + intercept) for x, y in zip(x_vals, y_vals)]
    std_error = (sum(r ** 2 for r in residuals) / (n - 2)) ** 0.5 if n > 2 else 0
    
    last_month_num = max(x_vals)
    future_x = [last_month_num + i + 1 for i in range(forecast_months)]
    future_y = [max(slope * x + intercept, 0) for x in future_x]
    
    confidence = 1.96
    lower_bound = [max(y - confidence * std_error, 0) for y in future_y]
    upper_bound = [y + confidence * std_error for y in future_y]
    
    month_order = ['1月', '2月', '3月', '4月', '5月', '6月', 
                   '7月', '8月', '9月', '10月', '11月', '12月']
    
    future_labels = []
    for x in future_x:
        if x <= 12:
            future_labels.append(month_order[x - 1])
        else:
            future_labels.append(f"次年{(x-1) % 12 + 1}月")
    
    total_forecast = sum(future_y)
    avg_monthly_forecast = total_forecast / forecast_months if forecast_months > 0 else 0
    
    current_avg = np.mean(y_vals)
    growth_rate = (avg_monthly_forecast - current_avg) / current_avg * 100 if current_avg > 0 else 0
    
    return {
        'slope': slope,
        'intercept': intercept,
        'std_error': std_error,
        'future_labels': future_labels,
        'future_values': future_y,
        'lower_bound': lower_bound,
        'upper_bound': upper_bound,
        'total_forecast': total_forecast,
        'avg_monthly_forecast': avg_monthly_forecast,
        'current_avg': current_avg,
        'growth_rate': growth_rate,
        'historical_months': n
    }


def analyze_seasonality(analyzer: FinancialAnalyzer) -> Dict[str, Any]:
    """分析季节性"""
    monthly_data = analyzer.get_monthly_trend_for_prediction()
    
    if len(monthly_data) == 0:
        return {
            'error': '暂无月度数据'
        }
    
    avg_amount = monthly_data['总金额'].mean()
    monthly_data['偏离均值(%)'] = ((monthly_data['总金额'] - avg_amount) / avg_amount * 100).round(1)
    
    high_season_threshold = 15
    low_season_threshold = -15
    
    high_seasons = monthly_data[monthly_data['偏离均值(%)'] > high_season_threshold]['月份'].tolist()
    low_seasons = monthly_data[monthly_data['偏离均值(%)'] < low_season_threshold]['月份'].tolist()
    
    max_deviation = monthly_data['偏离均值(%)'].max()
    min_deviation = monthly_data['偏离均值(%)'].min()
    max_month = monthly_data.loc[monthly_data['偏离均值(%)'].idxmax(), '月份']
    min_month = monthly_data.loc[monthly_data['偏离均值(%)'].idxmin(), '月份']
    
    return {
        'avg_amount': avg_amount,
        'high_seasons': high_seasons,
        'low_seasons': low_seasons,
        'max_deviation': max_deviation,
        'min_deviation': min_deviation,
        'max_month': max_month,
        'min_month': min_month,
        'monthly_data': monthly_data
    }


def display_trend_prediction(analyzer: FinancialAnalyzer) -> None:
    """显示费用趋势预测页面"""
    st.markdown("## 📈 费用趋势预测")
    st.markdown("---")
    
    monthly_data = analyzer.get_monthly_trend_for_prediction()
    
    if len(monthly_data) < 2:
        st.warning("数据不足，无法进行趋势预测（至少需要2个月数据）")
        return
    
    st.markdown("### 🔧 预测设置")
    
    col1, col2 = st.columns([1, 3])
    
    with col1:
        forecast_months = st.slider(
            "预测月份数",
            min_value=1,
            max_value=6,
            value=3,
            help="选择预测未来几个月的费用趋势"
        )
    
    prediction_metrics = calculate_prediction_metrics(analyzer, forecast_months)
    seasonality_analysis = analyze_seasonality(analyzer)
    
    st.markdown("---")
    
    st.markdown("### 📊 预测指标概览")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "预测期总费用",
            f"¥{prediction_metrics['total_forecast']:,.0f}",
            delta=f"未来{forecast_months}个月"
        )
    
    with col2:
        st.metric(
            "预测月均费用",
            f"¥{prediction_metrics['avg_monthly_forecast']:,.0f}",
            delta=f"{prediction_metrics['growth_rate']:+.1f}% vs 历史平均"
        )
    
    with col3:
        st.metric(
            "历史月均费用",
            f"¥{prediction_metrics['current_avg']:,.0f}",
            delta=f"基于{prediction_metrics['historical_months']}个月数据"
        )
    
    with col4:
        if prediction_metrics['growth_rate'] > 10:
            trend_icon = "📈"
            trend_text = "增长趋势"
        elif prediction_metrics['growth_rate'] > 0:
            trend_icon = "📊"
            trend_text = "小幅增长"
        elif prediction_metrics['growth_rate'] > -10:
            trend_icon = "📉"
            trend_text = "小幅下降"
        else:
            trend_icon = "⬇️"
            trend_text = "下降趋势"
        
        st.metric(
            "预测趋势",
            trend_text,
            delta=f"{prediction_metrics['growth_rate']:+.1f}%"
        )
    
    st.markdown("---")
    
    st.markdown("### 📈 趋势预测图表")
    
    tab1, tab2 = st.tabs(["趋势预测（含置信区间）", "季节性分析"])
    
    with tab1:
        st.plotly_chart(
            create_trend_prediction_chart(analyzer, forecast_months),
            use_container_width=True
        )
        
        st.markdown("#### 📋 预测详情")
        
        forecast_details = pd.DataFrame({
            '月份': prediction_metrics['future_labels'],
            '预测值': prediction_metrics['future_values'],
            '预测值(显示)': [f"¥{v:,.0f}" for v in prediction_metrics['future_values']],
            '置信区间下限': prediction_metrics['lower_bound'],
            '置信区间下限(显示)': [f"¥{v:,.0f}" for v in prediction_metrics['lower_bound']],
            '置信区间上限': prediction_metrics['upper_bound'],
            '置信区间上限(显示)': [f"¥{v:,.0f}" for v in prediction_metrics['upper_bound']]
        })
        
        st.dataframe(
            forecast_details[['月份', '预测值(显示)', '置信区间下限(显示)', '置信区间上限(显示)']],
            use_container_width=True,
            hide_index=True
        )
        
        st.markdown("#### 💡 预测说明")
        st.info("""
        **预测方法说明：**
        
        - **预测模型**：使用线性回归模型进行趋势预测
        - **置信区间**：阴影区域为95%置信区间，表示预测值的可能范围
        - **适用场景**：适用于趋势相对稳定的费用预测
        - **局限性**：未考虑季节性、突发事件等因素
        
        **建议：**
        - 预测结果仅供参考，实际费用可能受多种因素影响
        - 建议结合业务实际情况进行调整
        - 定期更新数据以提高预测准确性
        """)
    
    with tab2:
        st.plotly_chart(create_seasonality_chart(analyzer), use_container_width=True)
        
        st.markdown("#### 📊 季节性分析结果")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if seasonality_analysis.get('high_seasons'):
                st.success(f"""
                **旺季月份**
                
                {', '.join(seasonality_analysis['high_seasons'])}
                
                **最高月份：** {seasonality_analysis['max_month']}
                **偏离均值：** {seasonality_analysis['max_deviation']:+.1f}%
                """)
            else:
                st.info("无明显旺季月份")
        
        with col2:
            if seasonality_analysis.get('low_seasons'):
                st.warning(f"""
                **淡季月份**
                
                {', '.join(seasonality_analysis['low_seasons'])}
                
                **最低月份：** {seasonality_analysis['min_month']}
                **偏离均值：** {seasonality_analysis['min_deviation']:+.1f}%
                """)
            else:
                st.info("无明显淡季月份")
        
        with col3:
            st.info(f"""
            **统计数据**
            
            **月均费用：** ¥{seasonality_analysis['avg_amount']:,.0f}
            **最大波动：** {seasonality_analysis['max_deviation']:+.1f}%
            **最小波动：** {seasonality_analysis['min_deviation']:+.1f}%
            """)
        
        st.markdown("#### 💡 季节性分析建议")
        
        if seasonality_analysis.get('high_seasons') and seasonality_analysis.get('low_seasons'):
            st.markdown(f"""
            **基于季节性分析的建议：**
            
            1. **旺季准备**（{', '.join(seasonality_analysis['high_seasons'])}）：
               - 提前做好资金准备
               - 确保有足够的预算额度
               - 关注高费用科目，提前规划
            
            2. **淡季优化**（{', '.join(seasonality_analysis['low_seasons'])}）：
               - 利用淡季进行成本控制
               - 安排非紧急支出
               - 优化资源配置
            
            3. **预算规划：**
               - 根据季节性特点合理分配预算
               - 旺季预留充足资金
               - 淡季控制不必要支出
            """)
        else:
            st.info("季节性特征不明显，费用相对平稳。建议持续监控月度变化，及时发现异常波动。")
    
    st.markdown("---")
    
    st.markdown("### 📥 数据下载")
    
    if 'monthly_data' in seasonality_analysis:
        seasonality_df = seasonality_analysis['monthly_data'].copy()
        seasonality_df['总金额'] = seasonality_df['总金额'].apply(lambda x: f'¥{x:,.0f}')
        seasonality_df['平均金额'] = seasonality_df['平均金额'].apply(lambda x: f'¥{x:,.0f}')
        
        csv_seasonality = seasonality_df.to_csv(index=False, encoding='utf-8-sig')
        st.download_button(
            label="📥 下载季节性分析数据",
            data=csv_seasonality,
            file_name='季节性分析.csv',
            mime='text/csv'
        )
