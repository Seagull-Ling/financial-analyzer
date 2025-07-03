from typing import List, Optional, Dict, Tuple, Union, Any
import streamlit as st
from charts import create_subject_trend_chart, create_total_amount_trend_chart
import pandas as pd
from financial_analyzer import FinancialAnalyzer

def get_subject_specific_thresholds() -> Dict[str, Dict[str, Union[float, str]]]:
    """获取二级科目专用波动阈值配置（旅游业）"""
    return {
        # 办公费用类 - 相对稳定
        "办公费": {
            "low": 0.10,    # 办公费应该相对稳定
            "medium": 0.20,
            "high": 0.35,
            "business_context": "办公费用相对固定，大幅波动可能存在管控问题"
        },
        "水电费": {
            "low": 0.15,    # 季节性影响较小
            "medium": 0.25,
            "high": 0.40,
            "business_context": "水电费相对稳定，异常波动需核查"
        },
        
        # 人工成本类 - 阶段性波动
        "管理人员职工薪酬": {
            "low": 0.15,    # 可能因为招聘、涨薪有波动
            "medium": 0.30,
            "high": 0.50,
            "business_context": "薪酬波动可能因新员工入职、涨薪或奖金发放"
        },
        "员工福利费": {
            "low": 0.20,    # 福利支付不均匀
            "medium": 0.40,
            "high": 0.60,
            "business_context": "福利费发放不均匀，需关注是否有漏发或重复发放"
        },
        
        # 营销推广类 - 季节性强
        "营销费": {
            "low": 0.25,    # 旅游业营销有明显季节性
            "medium": 0.50,
            "high": 0.80,
            "business_context": "旅游业营销费季节性强，暑期等旺季偏高属正常"
        },
        "广告宣传费": {
            "low": 0.30,    # 营销活动集中投放
            "medium": 0.55,
            "high": 0.85,
            "business_context": "广告投放有明显的活动周期性，需关注ROI"
        },
        "业务招待费": {
            "low": 0.20,    # 客户拜访不均匀
            "medium": 0.40,
            "high": 0.65,
            "business_context": "业务招待费与客户拜访周期相关"
        },
        
        # 运营支持类 - 中等波动
        "差旅交通费": {
            "low": 0.20,    # 出差频率不固定
            "medium": 0.35,
            "high": 0.55,
            "business_context": "差旅费用与业务拓展活动相关"
        },
        "咨询费": {
            "low": 0.25,    # 项目性支出
            "medium": 0.50,
            "high": 0.75,
            "business_context": "咨询费多为项目性支出，波动相对正常"
        },
        
        # 默认阈值
        "默认": {
            "low": 0.20,
            "medium": 0.40,
            "high": 0.60,
            "business_context": "基于旅游业通用标准分析"
        }
    }

def analyze_subject_volatility(subject: str, cv: float) -> Tuple[str, str, str]:
    """
    分析特定二级科目的波动性
    
    Args:
        subject: 二级科目名称
        cv: 变异系数
        
    Returns:
        (风险级别, 状态描述, 专业建议)
    """
    thresholds_config = get_subject_specific_thresholds()
    
    # 获取该科目的专用阈值，如果没有则使用默认阈值
    subject_thresholds = thresholds_config.get(subject, thresholds_config["默认"])
    business_context = str(subject_thresholds["business_context"])
    
    if cv < float(subject_thresholds["low"]):
        return (
            "🟢 稳定", 
            f"【{subject}】波动稳定，符合预期",
            f"✅ {business_context}。当前控制良好，可关注进一步优化机会。"
        )
    elif cv < float(subject_thresholds["medium"]):
        return (
            "🟡 关注", 
            f"【{subject}】存在一定波动，需适度关注",
            f"⚠️ {business_context}。建议：1)核查波动月份的具体原因；2)建立该科目的月度监控机制。"
        )
    elif cv < float(subject_thresholds["high"]):
        return (
            "🟠 预警", 
            f"【{subject}】波动较大，需要重点管控",
            f"🚨 {business_context}。建议：1)逐月分析异常原因；2)建立审批控制机制；3)设置预算上限；4)加强业务部门沟通。"
        )
    else:
        return (
            "🔴 警报", 
            f"【{subject}】波动异常，需立即处理",
            f"🚨 {business_context}。紧急措施：1)立即暂停该科目非必要支出；2)启动专项核查；3)分析每笔异常支出；4)制定整改计划；5)加强审批控制。"
        )

def analyze_subject_trends(analyzer: FinancialAnalyzer) -> List[Dict[str, Any]]:
    """分析各主要二级科目的趋势"""
    if analyzer.combined_df is None or len(analyzer.combined_df) == 0:
        return []
    
    # 使用与图表相同的过滤逻辑
    filtered_df: pd.DataFrame = analyzer.combined_df[
        # 排除一级科目总计
        (~analyzer.combined_df['二级科目标准'].isin(['销售费用', '管理费用'])) &
        # 排除二级科目标准为空字符串的行
        (analyzer.combined_df['二级科目标准'].str.strip() != '') &
        # 排除二级科目标准为空值的行
        (analyzer.combined_df['二级科目标准'].notna()) &
        # 排除包含合计关键词的行
        (~analyzer.combined_df['二级科目标准'].str.contains('合计|小计|总计|汇总|总额', na=False)) &
        # 排除二级科目为空的行
        (analyzer.combined_df['二级科目'].str.strip() != '') &
        (analyzer.combined_df['二级科目'].notna()) &
        # 确保借方金额有效
        (analyzer.combined_df['借方'] > 0)
    ]
    
    if len(filtered_df) == 0:
        return []
    
    # 获取主要科目（按总金额排序前8名）
    subject_totals: pd.Series = filtered_df.groupby('二级科目标准')['借方'].sum().sort_values(ascending=False)
    top_subjects: List[str] = subject_totals.head(8).index.tolist()
    
    subject_analyses = []
    
    for subject in top_subjects:
        subject_data = filtered_df[filtered_df['二级科目标准'] == subject]
        if len(subject_data) > 0:
            # 按月统计
            monthly_data = subject_data.groupby('月份中文')['借方'].sum()
            
            if len(monthly_data) >= 3:  # 至少3个月数据才分析
                avg_amount = monthly_data.mean()
                std_amount = monthly_data.std()
                cv = std_amount / avg_amount if avg_amount > 0 else 0
                
                # 分析该科目的波动性
                risk_level, status_desc, recommendation = analyze_subject_volatility(subject, cv)
                
                # 找出异常月份
                z_scores = (monthly_data - avg_amount) / std_amount
                abnormal_months = []
                for month in monthly_data.index:
                    z_score = z_scores[month]
                    if abs(z_score) > 1.5:  # Z-score > 1.5认为异常
                        month_amount = monthly_data.loc[month]
                        deviation = (month_amount - avg_amount) / avg_amount * 100
                        abnormal_months.append({
                            'month': str(month),
                            'amount': float(month_amount),
                            'deviation': float(deviation),
                            'type': '偏高' if deviation > 0 else '偏低'
                        })
                
                subject_analyses.append({
                    'subject': subject,
                    'avg_amount': float(avg_amount),
                    'cv': float(cv),
                    'risk_level': risk_level,
                    'status_desc': status_desc,
                    'recommendation': recommendation,
                    'abnormal_months': abnormal_months,
                    'total_amount': float(subject_totals[subject]),
                    'data_points': len(monthly_data)
                })
    
    return subject_analyses

def display_trend_analysis(analyzer: FinancialAnalyzer) -> None:
    """显示趋势分析页面"""
    st.markdown("## 📈 二级科目趋势分析（旅游业专项）")
    
    # 显示趋势图表
    st.markdown("### 📊 主要科目月度趋势")
    
    # 根据状态显示不同的图表
    if st.session_state.get('show_total_trend', False):
        st.markdown("### 💰 总金额月度趋势（含预测）")
        st.plotly_chart(create_total_amount_trend_chart(analyzer), use_container_width=True)
    else:
        st.plotly_chart(create_subject_trend_chart(analyzer), use_container_width=True)
    
    # 图表下方的切换按钮
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        current_view = "总金额趋势" if st.session_state.get('show_total_trend', False) else "科目趋势"
        button_text = "📊 切换到科目趋势" if st.session_state.get('show_total_trend', False) else "💰 切换到总金额趋势"
        
        if st.button(button_text, use_container_width=True, type="primary"):
            st.session_state.show_total_trend = not st.session_state.get('show_total_trend', False)
            st.rerun()
    
    # 总金额趋势专项分析（占满整行宽度）
    if st.session_state.get('show_total_trend', False):
        if analyzer.combined_df is not None and len(analyzer.combined_df) > 0:
            filtered_df = analyzer.get_filtered_data_for_analysis()
            filtered_df = filtered_df[filtered_df['借方'] > 0]
            
            if len(filtered_df) > 0:
                # 按月汇总
                monthly_total = filtered_df.groupby('月份中文')['借方'].sum()
                
                if len(monthly_total) > 0:
                    st.markdown("#### 📊 总金额趋势分析")
                    
                    # 计算统计指标
                    avg_amount = monthly_total.mean()
                    max_amount = monthly_total.max()
                    min_amount = monthly_total.min()
                    std_amount = monthly_total.std()
                    cv = std_amount / avg_amount if avg_amount > 0 else 0
                    
                    # 显示核心指标
                    col1, col2, col3, col4 = st.columns(4)
                    with col1:
                        st.metric("月均总金额", f"¥{avg_amount:,.0f}")
                    with col2:
                        st.metric("最高月份", f"¥{max_amount:,.0f}")
                    with col3:
                        st.metric("最低月份", f"¥{min_amount:,.0f}")
                    with col4:
                        if cv < 0.2:
                            st.metric("波动状态", "稳定", delta="变异系数 {:.3f}".format(cv))
                        elif cv < 0.4:
                            st.metric("波动状态", "一般", delta="变异系数 {:.3f}".format(cv))
                        else:
                            st.metric("波动状态", "较大", delta="变异系数 {:.3f}".format(cv))
                    
                    # 找出异常月份
                    if len(monthly_total) >= 3:
                        z_scores = (monthly_total - avg_amount) / std_amount
                        abnormal_months = []
                        
                        for month in monthly_total.index:
                            z_score = z_scores[month]
                            if abs(z_score) > 1.5:  # Z-score > 1.5认为异常
                                month_amount = monthly_total.loc[month]
                                deviation = (month_amount - avg_amount) / avg_amount * 100
                                abnormal_months.append({
                                    'month': str(month),
                                    'amount': float(month_amount),
                                    'deviation': float(deviation),
                                    'type': '偏高' if deviation > 0 else '偏低'
                                })
                        
                        if abnormal_months:
                            st.markdown("#### ⚠️ 异常月份分析")
                            for abnormal in abnormal_months:
                                if abnormal['type'] == '偏高':
                                    st.warning(f"**{abnormal['month']}**: 总金额异常偏高 {abnormal['deviation']:+.1f}%（¥{abnormal['amount']:,.0f}）")
                                else:
                                    st.info(f"**{abnormal['month']}**: 总金额异常偏低 {abnormal['deviation']:+.1f}%（¥{abnormal['amount']:,.0f}）")
                        else:
                            st.success("✅ 总金额各月份均在正常范围内")
                    
                    # 提供专业建议
                    st.markdown("#### 💡 总金额趋势建议")
                    if cv < 0.2:
                        st.success("🟢 **趋势良好**：总金额月度变化稳定，费用控制效果良好，可维持现有管控措施。")
                    elif cv < 0.4:
                        st.warning("🟡 **适度关注**：总金额存在一定波动，建议：\n- 分析波动较大月份的具体原因\n- 加强月度预算管控\n- 建立月度费用预警机制")
                    else:
                        st.error("🔴 **重点管控**：总金额波动较大，需要：\n- 立即核查异常月份的费用构成\n- 建立严格的费用审批制度\n- 按科目设置月度预算上限\n- 加强费用预算执行监控")
    
    # 分析说明
    st.markdown("### 📋 分析说明")
    st.info("🏖️ **旅游业特色分析**：针对旅游行业特点，对不同科目设置个性化波动阈值。营销费等科目的季节性波动属正常，办公费等固定成本异常波动需重点关注。")
    
    # 二级科目专项分析
    subject_analyses = analyze_subject_trends(analyzer)
    
    if subject_analyses:
        st.markdown("### 🎯 主要科目专项分析")
        
        # 风险汇总
        risk_summary = {'🟢 稳定': 0, '🟡 关注': 0, '🟠 预警': 0, '🔴 警报': 0}
        for analysis in subject_analyses:
            risk_key = analysis['risk_level']
            if risk_key in risk_summary:
                risk_summary[risk_key] += 1
        
        # 显示风险概览
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("🟢 稳定", risk_summary['🟢 稳定'])
        with col2:
            st.metric("🟡 关注", risk_summary['🟡 关注'])
        with col3:
            st.metric("🟠 预警", risk_summary['🟠 预警'])
        with col4:
            st.metric("🔴 警报", risk_summary['🔴 警报'])
        
        st.markdown("---")
        
        # 详细科目分析
        for i, analysis in enumerate(subject_analyses):
            with st.expander(f"{analysis['risk_level']} {analysis['subject']} - {analysis['status_desc']}", 
                           expanded=('🟠' in analysis['risk_level'] or '🔴' in analysis['risk_level'])):
                
                col1, col2 = st.columns([2, 1])
                
                with col1:
                    st.markdown("#### 📊 基础指标")
                    st.write(f"💰 **月均金额**: ¥{analysis['avg_amount']:,.0f}")
                    st.write(f"💯 **总金额**: ¥{analysis['total_amount']:,.0f}")
                    st.write(f"📏 **波动系数**: {analysis['cv']:.3f}")
                    st.write(f"📅 **数据月份**: {analysis['data_points']}个月")
                
                with col2:
                    st.markdown("#### ⚠️ 风险状态")
                    st.write(f"**级别**: {analysis['risk_level']}")
                    
                    # 显示该科目的专用阈值
                    thresholds_config = get_subject_specific_thresholds()
                    subject_thresholds = thresholds_config.get(analysis['subject'], thresholds_config["默认"])
                    st.caption(f"阈值: 稳定<{subject_thresholds['low']:.2f}, 关注<{subject_thresholds['medium']:.2f}, 预警<{subject_thresholds['high']:.2f}")
                
                # 专业建议
                st.markdown("#### 💡 专业建议")
                st.info(analysis['recommendation'])
                
                # 异常月份分析
                if analysis['abnormal_months']:
                    st.markdown("#### 🚨 异常月份详情")
                    for abnormal in analysis['abnormal_months']:
                        if abnormal['type'] == '偏高':
                            st.warning(f"⚠️ **{abnormal['month']}**: 费用异常偏高 {abnormal['deviation']:+.1f}%（¥{abnormal['amount']:,.0f}）")
                        else:
                            st.info(f"ℹ️ **{abnormal['month']}**: 费用异常偏低 {abnormal['deviation']:+.1f}%（¥{abnormal['amount']:,.0f}）")
                else:
                    st.success("✅ 未检测到显著异常月份")
    
    # 月度统计分析
    if analyzer.combined_df is not None and len(analyzer.combined_df) > 0:
        # 使用与图表相同的过滤逻辑
        filtered_df: pd.DataFrame = analyzer.combined_df[
            # 排除一级科目总计
            (~analyzer.combined_df['二级科目标准'].isin(['销售费用', '管理费用'])) &
            # 排除二级科目标准为空字符串的行
            (analyzer.combined_df['二级科目标准'].str.strip() != '') &
            # 排除二级科目标准为空值的行
            (analyzer.combined_df['二级科目标准'].notna()) &
            # 排除包含合计关键词的行
            (~analyzer.combined_df['二级科目标准'].str.contains('合计|小计|总计|汇总|总额', na=False)) &
            # 排除二级科目为空的行
            (analyzer.combined_df['二级科目'].str.strip() != '') &
            (analyzer.combined_df['二级科目'].notna()) &
            # 确保借方金额有效
            (analyzer.combined_df['借方'] > 0)
        ]
        
        if len(filtered_df) > 0:
            st.markdown("### 📅 月度汇总统计")
            
            # 按月汇总
            monthly_summary: pd.DataFrame = filtered_df.groupby('月份中文')['借方'].agg(['sum', 'count', 'mean']).round(2)
            monthly_summary.columns = ['总金额', '交易次数', '平均金额']
            monthly_summary = monthly_summary.reset_index()
            
            # 按正确的月份顺序排序
            month_order: List[str] = ['1月', '2月', '3月', '4月', '5月', '6月', 
                          '7月', '8月', '9月', '10月', '11月', '12月']
            monthly_summary['月份中文'] = pd.Categorical(monthly_summary['月份中文'], 
                                                    categories=month_order, ordered=True)
            monthly_summary = monthly_summary.sort_values('月份中文').reset_index(drop=True)
            
            # 格式化金额显示
            monthly_summary_display = monthly_summary.copy()
            monthly_summary_display['总金额'] = monthly_summary_display['总金额'].apply(lambda x: f'¥{x:,.0f}')
            monthly_summary_display['平均金额'] = monthly_summary_display['平均金额'].apply(lambda x: f'¥{x:,.0f}')
            
            # 隐藏索引显示表格
            st.dataframe(monthly_summary_display, use_container_width=True, hide_index=True)
            
            # 下载月度数据
            csv_monthly: bytes = monthly_summary.to_csv(index=False).encode('utf-8-sig')
            st.download_button(
                label="📥 下载月度统计数据",
                data=csv_monthly,
                file_name='月度统计.csv',
                mime='text/csv'
            )
    else:
        st.warning("暂无数据进行分析") 