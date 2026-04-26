from typing import List, Dict, Tuple, Union, Any, Optional
import streamlit as st
import pandas as pd
from charts import create_third_level_stacked_chart
from financial_analyzer import FinancialAnalyzer

# 基于实际业务场景的专业分析基准
PROFESSIONAL_ANALYSIS_STANDARDS: Dict[str, Dict[str, Union[float, str, Dict, List[str]]]] = {
    # 办公费分析标准 - 房租是固定成本，占比高是良性的
    '办公费': {
        'rent_threshold': 0.70,  # 房租占办公费大于70%才是健康的
        'analysis_focus': 'rent_structure',
        'rent_keywords': ['房租', '租金', '租赁', '场地'],
        'other_keywords': ['办公用品', '设备', '水电', '物业', '网络', '通讯'],
        'description': '办公费用结构分析，重点关注房租占比'
    },
    # 管理人员职工薪酬 - 社保应占20-30%
    '管理人员职工薪酬': {
        'social_security_standard': {'min': 0.20, 'max': 0.30},  # 社保应占20-30%
        'analysis_focus': 'social_security_compliance',
        'salary_keywords': ['工资', '薪酬', '薪资', '基本工资'],
        'social_security_keywords': ['社保', '社会保险', '保险', '公积金', '五险一金'],
        'description': '职工薪酬结构分析，重点关注社保合规性'
    },
    # 营销费 - 推广费和物料费关联分析
    '营销费': {
        'analysis_focus': 'promotion_material_ratio',
        'promotion_keywords': ['推广费', '推广', '宣传推广', '广告推广', '线上推广', '线下推广'],
        'material_keywords': ['物料费', '物料', '宣传物料', '广告物料', '营销物料', '印刷物料'],
        'material_promotion_ratio': {'min': 0.15, 'max': 0.35},  # 物料费应占推广费的15-35%
        'promotion_dominance_threshold': 0.60,  # 推广费应占营销费的60%以上
        'description': '营销费用结构分析，重点关注推广费和物料费的配比关系'
    }
}

def analyze_third_level_structure(analyzer: FinancialAnalyzer) -> Dict[str, Dict]:
    """基于实际数据分析三级科目结构并生成专业建议"""
    # 首先分析实际数据结构
    data_structure: Dict[str, Any] = analyze_actual_data_structure(analyzer)
    if not data_structure.get('sample_data'):
        return {}
    
    # 创建基于实际数据的自适应分析
    adaptive_benchmarks: Dict[str, Dict] = create_adaptive_benchmarks(data_structure)
    
    analysis_results: Dict[str, Dict] = {}
    
    # 基于实际数据结构进行分析
    for second_level, benchmark_data in adaptive_benchmarks.items():
        actual_structure: Dict = benchmark_data.get('actual_structure', {})
        overall_insights: List[str] = benchmark_data.get('insights', [])
        
        # 准备分析结果
        subject_analysis: Dict = {
            'total_amount': data_structure['sample_data'][second_level]['total_amount'],
            'third_levels': {},
            'recommendations': [],
            'structure_analysis': True,  # 标记为结构分析而非基准对比
            'risk_level': 'normal'
        }
        
        # 处理每个三级科目的分析
        recommendations: List[str] = []
        risk_count: int = 0
        
        for third_level_name, structure_info in actual_structure.items():
            ratio: float = structure_info['ratio']
            amount: float = structure_info['amount']
            analysis: Dict[str, str] = structure_info['analysis']
            
            # 记录三级科目信息
            subject_analysis['third_levels'][third_level_name] = {
                'amount': amount,
                'ratio': ratio / 100,  # 转换为小数
                'ratio_percent': ratio,
                'status': analysis['status'],
                'insight': analysis['recommendation']
            }
            
            # 收集建议
            if analysis['recommendation']:
                recommendations.append(f"💡 {analysis['recommendation']}")
            
            # 计算风险等级
            if analysis['risk_level'] == 'medium':
                risk_count += 1
            elif analysis['risk_level'] == 'high':
                risk_count += 2
        
        # 添加整体洞察
        for insight in overall_insights:
            recommendations.append(insight)
        
        # 如果没有三级科目（只有一个项目，100%占比），跳过分析
        if len(actual_structure) <= 1:
            continue
        
        subject_analysis['recommendations'] = recommendations
        
        # 评估整体风险等级
        if risk_count >= 3:
            subject_analysis['risk_level'] = 'high'
        elif risk_count >= 1:
            subject_analysis['risk_level'] = 'medium'
        else:
            subject_analysis['risk_level'] = 'normal'
        
        analysis_results[second_level] = subject_analysis
    
    return analysis_results

def display_third_level_analysis(analyzer: FinancialAnalyzer) -> None:
    """显示三级科目分析页面"""
    st.markdown("## 🏗️ 三级科目构成分析")
    
    # 显示层叠柱状图
    st.plotly_chart(create_third_level_stacked_chart(analyzer), use_container_width=True)
    
    # 数据概览和调试信息
    data_structure: Dict[str, Any] = analyze_actual_data_structure(analyzer)
    if data_structure.get('sample_data'):
        st.markdown("### 📊 数据概览")
        
        # 显示可分析的科目概览
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("可分析二级科目", len(data_structure['sample_data']))
        with col2:
            total_items: int = sum([data['count'] for data in data_structure['sample_data'].values()])
            st.metric("三级科目总数", total_items)
        with col3:
            total_amount: float = sum([data['total_amount'] for data in data_structure['sample_data'].values()])
            st.metric("分析金额总计", f"¥{total_amount:,.0f}")
        
    
    # 专业分析洞察
    analysis_results: Dict[str, Dict] = analyze_third_level_structure(analyzer)
    if analysis_results:
        st.markdown("### 🎯 智能结构分析与专业建议")
        st.info("基于您的实际数据进行智能分析，自动排除100%占比的无效科目，提供针对性建议")
        
        # 总体风险评估
        risk_levels: List[str] = [data['risk_level'] for data in analysis_results.values()]
        high_risk_count: int = risk_levels.count('high')
        medium_risk_count: int = risk_levels.count('medium')
        normal_count: int = len(analysis_results) - high_risk_count - medium_risk_count
        
        col1, col2, col3 = st.columns(3)
        with col1:
            if high_risk_count > 0:
                st.error(f"🚨 高风险科目: {high_risk_count}个")
            else:
                st.success("✅ 无高风险科目")
        with col2:
            if medium_risk_count > 0:
                st.warning(f"⚠️ 中风险科目: {medium_risk_count}个")
            else:
                st.info("🔵 中风险科目: 0个")
        with col3:
            st.success(f"🟢 正常科目: {normal_count}个")
        
        # 详细分析报告
        for i, (second_level, analysis) in enumerate(analysis_results.items()):
            # 确定风险状态和图标
            risk_level: str = analysis['risk_level']
            risk_icons = {
                'high': '🔴 高风险',
                'medium': '🟡 中风险', 
                'normal': '🟢 正常'
            }
            risk_icon = risk_icons.get(risk_level, '🟢 正常')
            
            # 生成状态描述
            third_level_count = len(analysis['third_levels'])
            if risk_level == 'high':
                status_desc = f"结构异常，需立即关注（{third_level_count}个三级科目）"
            elif risk_level == 'medium':
                status_desc = f"结构存在优化空间（{third_level_count}个三级科目）"
            else:
                status_desc = f"结构合理，保持现状（{third_level_count}个三级科目）"
            
            # 智能展开逻辑：前3个默认展开，或高风险、中风险自动展开
            should_expand = (risk_level in ['high', 'medium'])
            
            with st.expander(f"{risk_icon} {second_level} - {status_desc}", expanded=should_expand):
                
                # 风险等级指示
                if risk_level == 'high':
                    st.error("🚨 高风险 - 需要立即关注")
                elif risk_level == 'medium':
                    st.warning("⚠️ 中风险 - 建议优化调整")
                else:
                    st.success("✅ 风险可控 - 保持现状")
                
                # 三级科目构成分析
                st.markdown("#### 📈 构成分析")
                third_levels: Dict = analysis['third_levels']
                
                if third_levels:
                    composition_data: List[Dict] = []
                    for third_level, data in third_levels.items():
                        composition_data.append({
                            '三级科目': third_level,
                            '金额': f"¥{data['amount']:,.0f}",
                            '占比': f"{data['ratio_percent']:.1f}%"
                        })
                    
                    composition_df: pd.DataFrame = pd.DataFrame(composition_data)
                    st.dataframe(composition_df, use_container_width=True, hide_index=True)
                
                # 结构分析详情
                if analysis.get('structure_analysis', False):
                    st.markdown("#### 🔍 费用结构深度分析")
                    st.info("基于实际数据进行的费用结构分析和专业建议")
                    
                    # 显示每个三级科目的详细分析
                    structure_data: List[Dict] = []
                    for third_level, third_data in third_levels.items():
                        status: str = third_data.get('status', 'normal')
                        status_emoji: str = {
                            # 通用状态
                            'dominant': '🔴 主导地位',
                            'major': '🟡 重要组成',
                            'significant': '🟢 重要项目',
                            'minor': '🔵 较小占比',
                            'minimal': '⚪ 极小占比',
                            'normal': '🟢 正常水平',
                            # 办公费专用状态
                            'healthy_rent': '🏢 健康房租',
                            'low_rent': '🚨 房租偏低',
                            'high_other': '⚠️ 其他偏高',
                            'normal_other': '✅ 其他正常',
                            # 薪酬专用状态
                            'social_security_low': '🚨 社保不足',
                            'social_security_normal': '✅ 社保合规',
                            'social_security_high': '⚠️ 社保偏高',
                            'salary_dominant': '⚠️ 工资主导',
                            'salary_normal': '✅ 工资正常',
                            'salary_low': '🔵 工资偏低',
                            'other_high': '⚠️ 其他偏高',
                            # 营销费专用状态
                            'promotion_dominant': '🎯 推广主导',
                            'promotion_major': '📢 推广重要',
                            'promotion_low': '📉 推广不足',
                            'material_normal': '📦 物料合理',
                            'material_low': '📉 物料不足',
                            'material_high': '📊 物料偏高',
                            'other_normal': '🔵 其他支出'
                        }.get(status, '🟢 正常水平')
                        
                        structure_data.append({
                            '三级科目': third_level,
                            '金额': f"¥{third_data['amount']:,.0f}",
                            '占比': f"{third_data['ratio_percent']:.1f}%",
                            '结构状态': status_emoji,
                            '专业洞察': third_data.get('insight', '暂无特殊洞察')[:50] + '...' if len(third_data.get('insight', '')) > 50 else third_data.get('insight', '暂无特殊洞察')
                        })
                    
                    if structure_data:
                        structure_df: pd.DataFrame = pd.DataFrame(structure_data)
                        st.dataframe(structure_df, use_container_width=True, hide_index=True)
                        
                        # 显示完整洞察（如果被截断）- 不使用嵌套expander
                        long_insights_exist = any(
                            len(third_data.get('insight', '')) > 50 
                            for third_data in third_levels.values()
                        )
                        
                        if long_insights_exist:
                            st.markdown("##### 📝 详细洞察")
                            for third_level, third_data in third_levels.items():
                                insight: str = third_data.get('insight', '')
                                if insight and len(insight) > 50:
                                    st.markdown(f"**{third_level}:**")
                                    st.info(insight)
                
                # 专业建议
                if analysis['recommendations']:
                    st.markdown("#### 💡 专业建议")
                    for i, rec in enumerate(analysis['recommendations'], 1):
                        if '📈' in rec or '高于' in rec:
                            st.warning(f"{i}. {rec}")
                        elif '📉' in rec or '低于' in rec:
                            st.info(f"{i}. {rec}")
                        else:
                            st.success(f"{i}. {rec}")
    else:
        st.warning("📋 暂无可分析的三级科目数据")
        st.info("""
        **可能的原因：**
        - 大部分二级科目只有一个三级科目（100%占比无分析价值）
        - 数据中缺少三级科目信息
        - 科目名称格式不符合 "一级-二级-三级" 的标准
        
        **建议：**
        - 检查Excel数据中的科目名称格式
        - 确保有足够的三级科目细分数据
        """)
    
    # 显示三级科目详细数据
    third_level_summary: pd.DataFrame = analyzer.get_third_level_summary()
    if len(third_level_summary) > 0:
        st.markdown("### 📋 三级科目明细数据")
        
        # 科目筛选功能
        col1, col2 = st.columns(2)
        with col1:
            # 不包含"全部"选项，用户必须选择具体科目
            unique_subjects: List[str] = list(third_level_summary['三级科目'].unique())
            selected_third_level: Optional[str] = st.selectbox(
                "筛选三级科目（选择后显示数据）",
                unique_subjects,
                index=None,  # 默认不选中任何项
                placeholder="请选择要查看的三级科目..."
            )
        
        # 只有选择了具体科目才显示数据
        if selected_third_level:
            filtered_data: pd.DataFrame = third_level_summary[third_level_summary['三级科目'] == selected_third_level]
            
            # 只显示前三列：三级科目、摘要、金额
            display_data: pd.DataFrame = filtered_data[['三级科目', '摘要', '金额']].copy()
            
            # 显示数据量控制
            st.markdown(f"#### 📄 {selected_third_level} 明细数据")
            
            total_rows = len(display_data)
            
            if total_rows > 10:
                # 默认显示前10行
                col1, col2 = st.columns([3, 1])
                with col1:
                    st.info(f"共 {total_rows} 条记录，默认显示前 10 条")
                with col2:
                    show_all = st.button("🔍 显示全部数据", key=f"show_all_{selected_third_level}")
                
                if show_all:
                    st.dataframe(display_data, use_container_width=True, hide_index=True)
                    st.success(f"✅ 已显示全部 {total_rows} 条记录")
                else:
                    st.dataframe(display_data.head(10), use_container_width=True, hide_index=True)
            else:
                # 数据量不大，直接显示全部
                st.dataframe(display_data, use_container_width=True, hide_index=True)
            
            # 下载三级科目数据
            csv_third: bytes = filtered_data.to_csv(index=False).encode('utf-8-sig')
            st.download_button(
                label="📥 下载当前筛选数据",
                data=csv_third,
                file_name=f'{selected_third_level}_明细.csv',
                mime='text/csv'
            )
            
            # 统计信息
            st.markdown("#### 📊 统计信息")
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("记录数量", len(filtered_data))
            with col2:
                st.metric("所属二级科目", filtered_data['二级科目'].iloc[0] if len(filtered_data) > 0 else "未知")
            with col3:
                st.metric("总金额", f"¥{filtered_data['金额'].sum():,.0f}")
        else:
            # 未选择科目时的提示
            st.info("👆 请先选择要查看的三级科目，然后即可查看详细数据")
            
            # 显示总体统计
            st.markdown("#### 📊 总体统计")
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("三级科目总数", len(third_level_summary['三级科目'].unique()))
            with col2:
                st.metric("涉及二级科目", len(third_level_summary['二级科目'].unique()))
            with col3:
                st.metric("总金额", f"¥{third_level_summary['金额'].sum():,.0f}")
            
    else:
        st.info("暂无三级科目数据进行分析")

def analyze_actual_data_structure(analyzer: FinancialAnalyzer) -> Dict[str, Any]:
    """分析实际的三级科目数据结构，使用正确的聚合数据和占比"""
    # 使用新的聚合方法，获取正确的占比计算
    third_level_aggregated: pd.DataFrame = analyzer.get_third_level_aggregated_summary()
    if len(third_level_aggregated) == 0:
        return {}
    
    data_structure: Dict[str, Any] = {
        'second_level_subjects': [],
        'third_level_distribution': {},
        'sample_data': {}
    }
    
    # 按二级科目分组分析
    for second_level in third_level_aggregated['二级科目标准'].unique():
        subject_data: pd.DataFrame = third_level_aggregated[third_level_aggregated['二级科目标准'] == second_level]
        
        # 只分析有多个三级科目的二级科目（避免100%占比的情况）
        unique_third_levels = subject_data['三级科目'].unique()
        if len(unique_third_levels) > 1:
            data_structure['second_level_subjects'].append(second_level)
            
            # 记录三级科目分布
            data_structure['third_level_distribution'][second_level] = unique_third_levels.tolist()
            
            # 记录样例数据 - 使用聚合后的正确数据
            total_amount: float = subject_data['总金额'].sum()
            third_level_details: List[Dict] = []
            
            for _, row in subject_data.iterrows():
                third_level_details.append({
                    'name': row['三级科目'],
                    'amount': row['总金额'],
                    'ratio': row['占比(%)']  # 使用预计算的正确占比
                })
            
            data_structure['sample_data'][second_level] = {
                'total_amount': total_amount,
                'count': len(subject_data),
                'details': third_level_details
            }
    
    return data_structure

def create_adaptive_benchmarks(data_structure: Dict[str, Any]) -> Dict[str, Dict]:
    """基于实际数据创建自适应基准"""
    adaptive_benchmarks: Dict[str, Dict] = {}
    
    for second_level, sample_data in data_structure.get('sample_data', {}).items():
        details: List[Dict] = sample_data.get('details', [])
        if len(details) <= 1:
            continue
            
        # 为每个二级科目创建自适应分析
        adaptive_benchmarks[second_level] = {
            'actual_structure': {},
            'analysis_type': 'structure_analysis',  # 结构分析而非基准对比
            'insights': []
        }
        
        # 分析实际结构
        for detail in details:
            name: str = detail['name']
            ratio: float = detail['ratio']
            amount: float = detail['amount']
            
            adaptive_benchmarks[second_level]['actual_structure'][name] = {
                'ratio': ratio,
                'amount': amount,
                'analysis': generate_structure_insight(name, ratio, second_level)
            }
        
        # 生成整体洞察
        adaptive_benchmarks[second_level]['insights'] = generate_overall_insights(second_level, details)
    
    return adaptive_benchmarks

def generate_structure_insight(third_level_name: str, ratio: float, second_level: str) -> Dict[str, str]:
    """基于业务场景生成专业分析洞察"""
    insight: Dict[str, str] = {
        'status': 'normal',
        'recommendation': '',
        'risk_level': 'low'
    }
    
    # 针对具体二级科目的专业分析
    if second_level in PROFESSIONAL_ANALYSIS_STANDARDS:
        return _analyze_professional_scenario(second_level, third_level_name, ratio)
    
    # 通用分析逻辑（保持原有逻辑作为兜底）
    if ratio >= 70:
        insight['status'] = 'dominant'
        insight['recommendation'] = f"{third_level_name}在{second_level}中占主导地位({ratio:.1f}%)，建议关注其费用合理性和必要性"
        insight['risk_level'] = 'medium'
    elif ratio >= 40:
        insight['status'] = 'major'
        insight['recommendation'] = f"{third_level_name}是{second_level}的主要组成部分({ratio:.1f}%)，需重点监控"
        insight['risk_level'] = 'low'
    elif ratio >= 20:
        insight['status'] = 'significant'
        insight['recommendation'] = f"{third_level_name}占{second_level}的{ratio:.1f}%，属于重要费用项目"
        insight['risk_level'] = 'low'
    elif ratio >= 5:
        insight['status'] = 'minor'
        insight['recommendation'] = f"{third_level_name}占比较小({ratio:.1f}%)，可作为成本优化关注点"
        insight['risk_level'] = 'low'
    else:
        insight['status'] = 'minimal'
        insight['recommendation'] = f"{third_level_name}占比很小({ratio:.1f}%)，可考虑是否有合并或优化空间"
        insight['risk_level'] = 'low'
    
    return insight

def _analyze_professional_scenario(second_level: str, third_level_name: str, ratio: float) -> Dict[str, str]:
    """专业业务场景分析"""
    config = PROFESSIONAL_ANALYSIS_STANDARDS[second_level]
    insight: Dict[str, str] = {'status': 'normal', 'recommendation': '', 'risk_level': 'low'}
    
    # 办公费分析 - 房租结构分析
    if second_level == '办公费':
        return _analyze_office_expense(third_level_name, ratio, config)
    
    # 管理人员职工薪酬 - 社保合规分析  
    elif second_level == '管理人员职工薪酬':
        return _analyze_salary_structure(third_level_name, ratio, config)
    
    # 营销费 - 行业对比分析
    elif second_level == '营销费':
        return _analyze_marketing_expense(third_level_name, ratio, config)
    
    return insight

def _analyze_office_expense(third_level_name: str, ratio: float, config: Dict) -> Dict[str, str]:
    """办公费专业分析 - 房租是固定成本，占比高是良性的"""
    insight: Dict[str, str] = {'status': 'normal', 'recommendation': '', 'risk_level': 'low'}
    name_lower = third_level_name.lower()
    
    # 识别是否为房租相关
    rent_keywords = config.get('rent_keywords', [])
    is_rent = isinstance(rent_keywords, list) and any(keyword in name_lower for keyword in rent_keywords)
    
    if is_rent:
        rent_threshold = config.get('rent_threshold', 0.7)
        if isinstance(rent_threshold, (int, float)):
            threshold_percent = rent_threshold * 100
            if ratio > threshold_percent:
                insight['status'] = 'healthy_rent'
                insight['recommendation'] = f"房租占办公费{ratio:.1f}%（>{threshold_percent}%），属于健康的固定成本结构，房租占主导有利于成本控制稳定性"
                insight['risk_level'] = 'low'
            else:
                insight['status'] = 'low_rent'
                insight['recommendation'] = f"房租占办公费{ratio:.1f}%（≤{threshold_percent}%），占比偏低，可能其他办公支出过高，建议检查办公成本结构"
                insight['risk_level'] = 'medium'
    else:
        # 非房租项目分析
        other_keywords = config.get('other_keywords', [])
        is_other_office = isinstance(other_keywords, list) and any(keyword in name_lower for keyword in other_keywords)
        if is_other_office:
            if ratio > 30:
                insight['status'] = 'high_other'
                insight['recommendation'] = f"{third_level_name}占办公费{ratio:.1f}%，占比较高，建议审查采购必要性和成本控制措施"
                insight['risk_level'] = 'medium'
            else:
                insight['status'] = 'normal_other'
                insight['recommendation'] = f"{third_level_name}占办公费{ratio:.1f}%，占比合理，属于正常办公支出"
                insight['risk_level'] = 'low'
        else:
            # 未识别的办公费用
            insight['recommendation'] = f"{third_level_name}占办公费{ratio:.1f}%，建议明确费用性质以便更精准的成本控制"
            insight['risk_level'] = 'low'
    
    return insight

def _analyze_salary_structure(third_level_name: str, ratio: float, config: Dict) -> Dict[str, str]:
    """管理人员职工薪酬专业分析 - 社保合规性检查"""
    insight: Dict[str, str] = {'status': 'normal', 'recommendation': '', 'risk_level': 'low'}
    name_lower = third_level_name.lower()
    
    # 识别是否为社保相关
    social_keywords = config.get('social_security_keywords', [])
    salary_keywords = config.get('salary_keywords', [])
    is_social_security = isinstance(social_keywords, list) and any(keyword in name_lower for keyword in social_keywords)
    is_salary = isinstance(salary_keywords, list) and any(keyword in name_lower for keyword in salary_keywords)
    
    if is_social_security:
        # 社保占比分析
        social_standard = config.get('social_security_standard', {})
        if isinstance(social_standard, dict):
            social_min = social_standard.get('min', 0.2) * 100 if isinstance(social_standard.get('min'), (int, float)) else 20
            social_max = social_standard.get('max', 0.3) * 100 if isinstance(social_standard.get('max'), (int, float)) else 30
            
            if ratio < social_min:
                insight['status'] = 'social_security_low'
                insight['recommendation'] = f"🚨 社保占薪酬{ratio:.1f}%，远低于正常标准{social_min}-{social_max}%，可能存在社保缴纳不足问题，建议核实缴费基数和比例的合规性"
                insight['risk_level'] = 'high'
            elif ratio <= social_max:
                insight['status'] = 'social_security_normal'
                insight['recommendation'] = f"✅ 社保占薪酬{ratio:.1f}%，符合{social_min}-{social_max}%的正常标准，社保缴纳合规"
                insight['risk_level'] = 'low'
            else:
                insight['status'] = 'social_security_high'
                insight['recommendation'] = f"⚠️ 社保占薪酬{ratio:.1f}%，高于正常标准{social_max}%，可能存在高管或高薪员工，或缴费基数过高"
                insight['risk_level'] = 'medium'
    
    elif is_salary:
        # 工资占比分析
        if ratio > 85:
            insight['status'] = 'salary_dominant'
            insight['recommendation'] = f"工资占薪酬{ratio:.1f}%，占比过高可能意味着社保等其他薪酬成本偏低，建议检查薪酬结构完整性"
            insight['risk_level'] = 'medium'
        elif ratio >= 70:
            insight['status'] = 'salary_normal'
            insight['recommendation'] = f"工资占薪酬{ratio:.1f}%，占比合理，薪酬结构相对健康"
            insight['risk_level'] = 'low'
        else:
            insight['status'] = 'salary_low'
            insight['recommendation'] = f"工资占薪酬{ratio:.1f}%，占比较低，可能其他薪酬成本（社保、福利等）占比较高"
            insight['risk_level'] = 'low'
    
    else:
        # 其他薪酬项目
        if ratio > 20:
            insight['status'] = 'other_high'
            insight['recommendation'] = f"{third_level_name}占薪酬{ratio:.1f}%，占比较高，建议明确费用性质和合理性"
            insight['risk_level'] = 'medium'
        else:
            insight['recommendation'] = f"{third_level_name}占薪酬{ratio:.1f}%，属于其他薪酬成本"
            insight['risk_level'] = 'low'
    
    return insight

def _analyze_marketing_expense(third_level_name: str, ratio: float, config: Dict) -> Dict[str, str]:
    """营销费专业分析 - 推广费和物料费关联分析"""
    insight: Dict[str, str] = {'status': 'normal', 'recommendation': '', 'risk_level': 'low'}
    name_lower = third_level_name.lower()
    
    # 识别费用类型
    promotion_keywords = config.get('promotion_keywords', [])
    material_keywords = config.get('material_keywords', [])
    
    is_promotion = isinstance(promotion_keywords, list) and any(keyword in name_lower for keyword in promotion_keywords)
    is_material = isinstance(material_keywords, list) and any(keyword in name_lower for keyword in material_keywords)
    
    promotion_dominance = config.get('promotion_dominance_threshold', 0.6)
    promotion_threshold = promotion_dominance * 100 if isinstance(promotion_dominance, (int, float)) else 60.0
    
    if is_promotion:
        # 推广费分析
        if ratio >= promotion_threshold:
            insight['status'] = 'promotion_dominant'
            insight['recommendation'] = f"推广费占营销费{ratio:.1f}%，是营销投入的主要部分，符合推广导向的营销策略"
            insight['risk_level'] = 'low'
        elif ratio >= 40:
            insight['status'] = 'promotion_major'
            insight['recommendation'] = f"推广费占营销费{ratio:.1f}%，投入合理，建议持续优化推广效果和ROI"
            insight['risk_level'] = 'low'
        else:
            insight['status'] = 'promotion_low'
            insight['recommendation'] = f"推广费占营销费{ratio:.1f}%，占比较低，建议评估是否需要加大推广投入力度"
            insight['risk_level'] = 'medium'
    
    elif is_material:
        # 物料费分析 - 需要配合推广费分析
        material_ratio_config = config.get('material_promotion_ratio', {})
        if isinstance(material_ratio_config, dict):
            material_min = material_ratio_config.get('min', 0.15) * 100
            material_max = material_ratio_config.get('max', 0.35) * 100
            
            if ratio < material_min:
                insight['status'] = 'material_low'
                insight['recommendation'] = f"物料费占营销费{ratio:.1f}%，可能物料投入不足，建议评估是否需要增加宣传物料支持推广活动"
                insight['risk_level'] = 'medium'
            elif ratio <= material_max:
                insight['status'] = 'material_normal'
                insight['recommendation'] = f"物料费占营销费{ratio:.1f}%，物料投入合理，与推广活动形成良好配合"
                insight['risk_level'] = 'low'
            else:
                insight['status'] = 'material_high'
                insight['recommendation'] = f"物料费占营销费{ratio:.1f}%，物料投入较高，建议检查物料使用效率和成本控制"
                insight['risk_level'] = 'medium'
    
    else:
        # 其他营销费用
        if ratio > 30:
            insight['status'] = 'other_high'
            insight['recommendation'] = f"{third_level_name}占营销费{ratio:.1f}%，占比较高，建议明确费用性质并评估其对营销效果的贡献"
            insight['risk_level'] = 'medium'
        else:
            insight['status'] = 'other_normal'
            insight['recommendation'] = f"{third_level_name}占营销费{ratio:.1f}%，属于其他营销支出"
            insight['risk_level'] = 'low'
    
    return insight

def generate_overall_insights(second_level: str, details: List[Dict]) -> List[str]:
    """生成二级科目的整体洞察"""
    insights: List[str] = []
    
    # 专业场景的整体洞察
    if second_level in PROFESSIONAL_ANALYSIS_STANDARDS:
        insights.extend(_generate_professional_overall_insights(second_level, details))
    
    # 通用集中度分析
    sorted_details = sorted(details, key=lambda x: x['ratio'], reverse=True)
    top_item_ratio: float = sorted_details[0]['ratio']
    top_2_ratio: float = sum([item['ratio'] for item in sorted_details[:2]])
    
    if top_item_ratio >= 80:
        insights.append(f"⚠️ 费用结构高度集中：{sorted_details[0]['name']}占{top_item_ratio:.1f}%，存在集中度风险")
    elif top_2_ratio >= 80:
        insights.append(f"📊 费用结构较为集中：前两项占{top_2_ratio:.1f}%，结构相对稳定")
    else:
        insights.append(f"✅ 费用结构分散度良好：前两项占{top_2_ratio:.1f}%，风险分散")
    
    # 项目数量分析
    item_count: int = len(details)
    if item_count >= 5:
        insights.append(f"🔍 费用项目较多({item_count}项)，建议定期审查各项目的必要性")
    elif item_count == 2:
        insights.append(f"📝 费用结构简单({item_count}项)，便于管理和控制")
    
    return insights

def _generate_professional_overall_insights(second_level: str, details: List[Dict]) -> List[str]:
    """专业场景的整体洞察"""
    insights: List[str] = []
    config = PROFESSIONAL_ANALYSIS_STANDARDS[second_level]
    
    if second_level == '办公费':
        # 办公费整体分析
        rent_items = []
        other_items = []
        rent_keywords = config.get('rent_keywords', [])
        
        for detail in details:
            name_lower = detail['name'].lower()
            if isinstance(rent_keywords, list) and any(keyword in name_lower for keyword in rent_keywords):
                rent_items.append(detail)
            else:
                other_items.append(detail)
        
        if rent_items:
            total_rent_ratio = sum([item['ratio'] for item in rent_items])
            rent_threshold = config.get('rent_threshold', 0.7)
            if isinstance(rent_threshold, (int, float)):
                threshold_percent = rent_threshold * 100
                if total_rent_ratio > threshold_percent:
                    insights.append(f"🏢 房租类支出占办公费{total_rent_ratio:.1f}%，属于健康的固定成本结构")
                else:
                    insights.append(f"🏢 房租类支出占办公费{total_rent_ratio:.1f}%，占比偏低，可能其他办公支出过高")
        
        if other_items:
            total_other_ratio = sum([item['ratio'] for item in other_items])
            insights.append(f"📦 其他办公支出占{total_other_ratio:.1f}%，包含办公用品、设备等可变成本")
    
    elif second_level == '管理人员职工薪酬':
        # 薪酬结构整体分析
        social_security_items = []
        salary_items = []
        social_keywords = config.get('social_security_keywords', [])
        salary_keywords = config.get('salary_keywords', [])
        
        for detail in details:
            name_lower = detail['name'].lower()
            if isinstance(social_keywords, list) and any(keyword in name_lower for keyword in social_keywords):
                social_security_items.append(detail)
            elif isinstance(salary_keywords, list) and any(keyword in name_lower for keyword in salary_keywords):
                salary_items.append(detail)
        
        if social_security_items:
            total_social_ratio = sum([item['ratio'] for item in social_security_items])
            social_standard = config.get('social_security_standard', {})
            if isinstance(social_standard, dict):
                social_min = social_standard.get('min', 0.2) * 100 if isinstance(social_standard.get('min'), (int, float)) else 20
                social_max = social_standard.get('max', 0.3) * 100 if isinstance(social_standard.get('max'), (int, float)) else 30
                
                if total_social_ratio < social_min:
                    insights.append(f"🚨 社保类支出总占比{total_social_ratio:.1f}%，低于标准{social_min}-{social_max}%，存在合规风险")
                elif total_social_ratio <= social_max:
                    insights.append(f"✅ 社保类支出总占比{total_social_ratio:.1f}%，符合合规标准")
                else:
                    insights.append(f"⚠️ 社保类支出总占比{total_social_ratio:.1f}%，高于标准但可能包含其他福利")
        
        if salary_items:
            total_salary_ratio = sum([item['ratio'] for item in salary_items])
            insights.append(f"💰 工资类支出占{total_salary_ratio:.1f}%，是薪酬的主要组成部分")
    
    elif second_level == '营销费':
        # 营销费用整体分析 - 推广费和物料费配比
        promotion_items = []
        material_items = []
        other_items = []
        
        promotion_keywords = config.get('promotion_keywords', [])
        material_keywords = config.get('material_keywords', [])
        
        for detail in details:
            name_lower = detail['name'].lower()
            if isinstance(promotion_keywords, list) and any(keyword in name_lower for keyword in promotion_keywords):
                promotion_items.append(detail)
            elif isinstance(material_keywords, list) and any(keyword in name_lower for keyword in material_keywords):
                material_items.append(detail)
            else:
                other_items.append(detail)
        
        total_promotion_ratio = sum([item['ratio'] for item in promotion_items])
        total_material_ratio = sum([item['ratio'] for item in material_items])
        total_other_ratio = sum([item['ratio'] for item in other_items])
        
        # 推广费分析
        promotion_dominance = config.get('promotion_dominance_threshold', 0.6)
        if isinstance(promotion_dominance, (int, float)):
            promotion_threshold = promotion_dominance * 100
            if promotion_items:
                if total_promotion_ratio >= promotion_threshold:
                    insights.append(f"📢 推广费占营销费{total_promotion_ratio:.1f}%，推广导向明确，营销策略重点突出")
                else:
                    insights.append(f"📢 推广费占营销费{total_promotion_ratio:.1f}%，低于建议的{promotion_threshold}%，可考虑加大推广投入")
        
        # 物料费配比分析
        if material_items and promotion_items:
            material_promotion_ratio = total_material_ratio / total_promotion_ratio if total_promotion_ratio > 0 else 0
            material_config = config.get('material_promotion_ratio', {})
            if isinstance(material_config, dict):
                material_min = material_config.get('min', 0.15) * 100
                material_max = material_config.get('max', 0.35) * 100
                
                if material_promotion_ratio * 100 >= material_min and material_promotion_ratio * 100 <= material_max:
                    insights.append(f"🎯 物料费与推广费配比{material_promotion_ratio*100:.1f}%，配比合理，推广与物料支持形成良好配合")
                elif material_promotion_ratio * 100 < material_min:
                    insights.append(f"⚠️ 物料费占推广费{material_promotion_ratio*100:.1f}%，配比偏低，建议增加物料投入支持推广活动")
                else:
                    insights.append(f"📊 物料费占推广费{material_promotion_ratio*100:.1f}%，配比较高，建议优化物料使用效率")
        elif material_items:
            insights.append(f"📦 物料费占营销费{total_material_ratio:.1f}%，但缺乏推广费配合，建议明确营销策略")
        
        # 其他费用分析
        if other_items and total_other_ratio > 30:
            insights.append(f"❓ 其他营销费用占{total_other_ratio:.1f}%，占比较高，建议明确费用性质和营销贡献度")
    
    return insights 