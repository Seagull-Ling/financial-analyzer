from typing import Dict, Any, List
import streamlit as st
import pandas as pd
import numpy as np
from charts import create_anomaly_scatter_chart, create_volatility_alert_chart
from financial_analyzer import FinancialAnalyzer


def detect_anomalies(analyzer: FinancialAnalyzer, z_threshold: float = 2.0) -> Dict[str, Any]:
    """检测异常费用记录"""
    all_records = analyzer.get_all_records_for_anomaly()
    
    if len(all_records) == 0:
        return {
            'error': '暂无数据'
        }
    
    subject_means = all_records.groupby('二级科目标准')['借方'].mean()
    subject_stds = all_records.groupby('二级科目标准')['借方'].std()
    
    def get_z_score(row):
        subject = row['二级科目标准']
        amount = row['借方']
        mean = subject_means.get(subject, amount)
        std = subject_stds.get(subject, 0)
        if std == 0:
            return 0.0
        return (amount - mean) / std
    
    all_records['Z-score'] = all_records.apply(get_z_score, axis=1)
    all_records['是否异常'] = all_records['Z-score'].abs() > z_threshold
    
    anomaly_records = all_records[all_records['是否异常']].copy()
    normal_records = all_records[~all_records['是否异常']].copy()
    
    high_anomalies = anomaly_records[anomaly_records['Z-score'] > z_threshold]
    low_anomalies = anomaly_records[anomaly_records['Z-score'] < -z_threshold]
    
    return {
        'all_records': all_records,
        'anomaly_records': anomaly_records,
        'normal_records': normal_records,
        'total_count': len(all_records),
        'anomaly_count': len(anomaly_records),
        'normal_count': len(normal_records),
        'high_anomaly_count': len(high_anomalies),
        'low_anomaly_count': len(low_anomalies),
        'anomaly_ratio': len(anomaly_records) / len(all_records) * 100 if len(all_records) > 0 else 0,
        'z_threshold': z_threshold
    }


def analyze_monthly_volatility(analyzer: FinancialAnalyzer) -> Dict[str, Any]:
    """分析月度波动"""
    monthly_data = analyzer.get_monthly_trend_for_prediction()
    
    if len(monthly_data) < 2:
        return {
            'error': '数据不足，无法分析波动（至少需要2个月数据）'
        }
    
    monthly_data = monthly_data.sort_values('月份数值')
    monthly_data['环比变化(%)'] = monthly_data['总金额'].pct_change() * 100
    monthly_data['环比变化(%)'] = monthly_data['环比变化(%)'].fillna(0).round(1)
    
    def get_alert_level(change):
        if change > 30:
            return '高风险'
        elif change > 15:
            return '中风险'
        elif change < -20:
            return '下降预警'
        else:
            return '正常'
    
    monthly_data['预警级别'] = monthly_data['环比变化(%)'].apply(get_alert_level)
    
    high_risk_months = monthly_data[monthly_data['预警级别'] == '高风险']['月份'].tolist()
    medium_risk_months = monthly_data[monthly_data['预警级别'] == '中风险']['月份'].tolist()
    low_risk_months = monthly_data[monthly_data['预警级别'] == '下降预警']['月份'].tolist()
    
    return {
        'monthly_data': monthly_data,
        'high_risk_months': high_risk_months,
        'medium_risk_months': medium_risk_months,
        'low_risk_months': low_risk_months,
        'high_risk_count': len(high_risk_months),
        'medium_risk_count': len(medium_risk_months),
        'low_risk_count': len(low_risk_months)
    }


def display_anomaly_detection(analyzer: FinancialAnalyzer) -> None:
    """显示异常费用检测页面"""
    st.markdown("## 🚨 异常费用检测")
    st.markdown("---")
    
    st.markdown("### 🔧 检测设置")
    
    col1, col2 = st.columns([1, 3])
    
    with col1:
        z_threshold = st.slider(
            "异常检测阈值（Z-score）",
            min_value=1.0,
            max_value=3.0,
            value=2.0,
            step=0.5,
            help="Z-score绝对值超过此值的记录将被标记为异常。值越小检测越敏感，值越大检测越宽松。"
        )
    
    anomaly_results = detect_anomalies(analyzer, z_threshold)
    volatility_results = analyze_monthly_volatility(analyzer)
    
    if 'error' in anomaly_results:
        st.warning(anomaly_results['error'])
        return
    
    st.markdown("---")
    
    st.markdown("### 📊 异常检测概览")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "总记录数",
            f"{anomaly_results['total_count']:,}"
        )
    
    with col2:
        st.metric(
            "异常记录数",
            f"{anomaly_results['anomaly_count']:,}",
            delta=f"{anomaly_results['anomaly_ratio']:.1f}%"
        )
    
    with col3:
        st.metric(
            "偏高异常",
            f"{anomaly_results['high_anomaly_count']:,}",
            delta="金额高于均值"
        )
    
    with col4:
        st.metric(
            "偏低异常",
            f"{anomaly_results['low_anomaly_count']:,}",
            delta="金额低于均值"
        )
    
    st.markdown("---")
    
    st.markdown("### 📈 可视化分析")
    
    tab1, tab2 = st.tabs(["异常记录散点图", "月度波动预警"])
    
    with tab1:
        st.plotly_chart(create_anomaly_scatter_chart(analyzer), use_container_width=True)
        
        st.markdown("#### 📋 散点图说明")
        st.info(f"""
        **异常检测说明：**
        
        - **蓝色点**：正常记录（Z-score ≤ {z_threshold}）
        - **红色X**：异常记录（Z-score > {z_threshold}）
        
        **Z-score计算方法：**
        Z-score = (单笔金额 - 该科目平均金额) / 该科目标准差
        
        **阈值设置：**
        - Z-score > 2：约5%的概率属于正常波动（95%置信区间外）
        - Z-score > 3：约0.3%的概率属于正常波动（99.7%置信区间外）
        
        当前检测阈值：Z-score > {z_threshold}
        """)
    
    with tab2:
        if 'error' in volatility_results:
            st.warning(volatility_results['error'])
        else:
            st.plotly_chart(create_volatility_alert_chart(analyzer), use_container_width=True)
            
            st.markdown("#### 📊 波动预警分析")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                if volatility_results['high_risk_months']:
                    st.error(f"""
                    **高风险月份**
                    
                    {', '.join(volatility_results['high_risk_months'])}
                    
                    **特征：** 环比增长 > 30%
                    **建议：** 立即核查增长原因
                    """)
                else:
                    st.success("无高风险月份")
            
            with col2:
                if volatility_results['medium_risk_months']:
                    st.warning(f"""
                    **中风险月份**
                    
                    {', '.join(volatility_results['medium_risk_months'])}
                    
                    **特征：** 环比增长 15%~30%
                    **建议：** 关注并分析原因
                    """)
                else:
                    st.success("无中风险月份")
            
            with col3:
                if volatility_results['low_risk_months']:
                    st.info(f"""
                    **下降预警月份**
                    
                    {', '.join(volatility_results['low_risk_months'])}
                    
                    **特征：** 环比下降 > 20%
                    **建议：** 确认是否正常
                    """)
                else:
                    st.success("无下降预警月份")
    
    st.markdown("---")
    
    st.markdown("### 🔍 异常记录详情")
    
    if anomaly_results['anomaly_count'] > 0:
        anomaly_records = anomaly_results['anomaly_records'].copy()
        
        anomaly_records['金额'] = anomaly_records['借方'].apply(lambda x: f'¥{x:,.0f}')
        anomaly_records['Z-score'] = anomaly_records['Z-score'].round(2)
        
        anomaly_records['异常类型'] = anomaly_records['Z-score'].apply(
            lambda x: '偏高' if x > 0 else '偏低'
        )
        
        display_columns = [
            '日期', '二级科目标准', '三级科目', '金额', 
            '异常类型', 'Z-score', '部门', '费用大类', '月份中文'
        ]
        
        available_columns = [col for col in display_columns if col in anomaly_records.columns]
        
        col1, col2 = st.columns([1, 3])
        
        with col1:
            anomaly_type_filter = st.selectbox(
                "筛选异常类型",
                ["全部", "偏高", "偏低"]
            )
        
        if anomaly_type_filter != "全部":
            filtered_anomalies = anomaly_records[anomaly_records['异常类型'] == anomaly_type_filter]
        else:
            filtered_anomalies = anomaly_records
        
        st.dataframe(
            filtered_anomalies[available_columns],
            use_container_width=True,
            hide_index=True
        )
        
        st.markdown("#### 📊 异常统计分析")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("##### 按二级科目统计")
            subject_anomaly = anomaly_records.groupby('二级科目标准').agg({
                '借方': ['count', 'mean']
            }).round(2)
            subject_anomaly.columns = ['异常次数', '平均金额']
            subject_anomaly = subject_anomaly.sort_values('异常次数', ascending=False)
            
            st.dataframe(subject_anomaly, use_container_width=True)
        
        with col2:
            st.markdown("##### 按部门统计")
            if '部门' in anomaly_records.columns:
                dept_anomaly = anomaly_records.groupby('部门').agg({
                    '借方': ['count', 'mean']
                }).round(2)
                dept_anomaly.columns = ['异常次数', '平均金额']
                dept_anomaly = dept_anomaly.sort_values('异常次数', ascending=False)
                
                st.dataframe(dept_anomaly, use_container_width=True)
            else:
                st.info("数据中无部门信息")
        
        st.markdown("#### 💡 异常分析建议")
        
        if anomaly_results['anomaly_ratio'] > 10:
            st.error(f"""
            **异常比例较高（{anomaly_results['anomaly_ratio']:.1f}%）**
            
            **可能原因：**
            - 数据分布较为分散
            - 存在大额特殊支出
            - 科目分类可能需要优化
            
            **建议行动：**
            1. 优先检查Z-score较高的异常记录
            2. 确认是否为正常业务支出
            3. 考虑调整科目分类
            4. 设置合理的预算预警阈值
            """)
        elif anomaly_results['anomaly_ratio'] > 5:
            st.warning(f"""
            **异常比例适中（{anomaly_results['anomaly_ratio']:.1f}%）**
            
            **建议行动：**
            1. 逐一核实异常记录的真实性
            2. 分析异常是否为偶发事件
            3. 对高频异常科目加强监控
            """)
        else:
            st.success(f"""
            **异常比例较低（{anomaly_results['anomaly_ratio']:.1f}%）**
            
            **评价：**
            - 费用记录整体较为规范
            - 异常记录属于正常波动范围
            
            **建议：**
            1. 保持现有监控机制
            2. 定期复核异常记录
            3. 持续优化检测阈值
            """)
        
        csv_anomalies = anomaly_records.to_csv(index=False, encoding='utf-8-sig')
        st.download_button(
            label="📥 下载异常记录详情",
            data=csv_anomalies,
            file_name='异常费用记录.csv',
            mime='text/csv'
        )
    else:
        st.success(f"""
        **未检测到异常记录**
        
        - 所有记录的Z-score均 ≤ {z_threshold}
        - 费用记录整体较为规范
        
        **建议：**
        1. 保持现有监控机制
        2. 可适当降低检测阈值以提高敏感度
        3. 定期进行费用分析
        """)
