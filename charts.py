from typing import List, Optional
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from financial_analyzer import FinancialAnalyzer

def create_subject_comparison_chart(analyzer: FinancialAnalyzer) -> go.Figure:
    """创建二级科目对比图表（层叠柱状图）"""
    summary: pd.DataFrame = analyzer.get_subject_summary()
    if len(summary) == 0:
        return go.Figure()
    
    # 获取前12个主要科目
    top_subjects: pd.DataFrame = summary.head(12)
    
    # 为每个二级科目准备销售费用和管理费用的数据
    subjects: List[str] = top_subjects['二级科目标准'].tolist()
    sales_amounts: List[float] = []
    admin_amounts: List[float] = []
    
    for subject in subjects:
        # 获取该科目在销售费用和管理费用中的金额
        subject_data: pd.DataFrame = top_subjects[top_subjects['二级科目标准'] == subject]
        
        sales_amount: float = 0.0
        admin_amount: float = 0.0
        
        # 从原始数据中分别统计销售费用和管理费用
        if analyzer.combined_df is not None:
            # 使用统一的过滤逻辑
            filtered_df: pd.DataFrame = analyzer.get_filtered_data_for_analysis()
            subject_filtered: pd.DataFrame = filtered_df[filtered_df['二级科目标准'] == subject]
            
            if len(subject_filtered) > 0 and '费用大类' in subject_filtered.columns:
                sales_data: pd.DataFrame = subject_filtered[subject_filtered['费用大类'] == '销售费用']
                admin_data: pd.DataFrame = subject_filtered[subject_filtered['费用大类'] == '管理费用']
                
                sales_amount = sales_data['借方'].sum() if len(sales_data) > 0 else 0.0
                admin_amount = admin_data['借方'].sum() if len(admin_data) > 0 else 0.0
        
        sales_amounts.append(sales_amount)
        admin_amounts.append(admin_amount)
    
    # 计算每个科目的总金额和占比
    total_amounts: List[float] = [s + a for s, a in zip(sales_amounts, admin_amounts)]
    sales_ratios: List[float] = [s / t * 100 if t > 0 else 0 for s, t in zip(sales_amounts, total_amounts)]
    admin_ratios: List[float] = [a / t * 100 if t > 0 else 0 for a, t in zip(admin_amounts, total_amounts)]
    
    # 准备每个科目的底部（占比大的）和顶部（占比小的）数据
    bottom_amounts: List[float] = []  # 占比大的，放在底部
    top_amounts: List[float] = []     # 占比小的，放在顶部
    bottom_text: List[str] = []       # 底部文本
    top_text: List[str] = []          # 顶部文本
    bottom_ratios: List[float] = []   # 底部占比
    top_ratios: List[float] = []      # 顶部占比
    bottom_types: List[str] = []      # 底部类型名称
    top_types: List[str] = []         # 顶部类型名称
    bottom_colors: List[str] = []     # 底部颜色
    top_colors: List[str] = []        # 顶部颜色
    
    for i, (sales_amt, admin_amt, sales_ratio, admin_ratio) in enumerate(zip(sales_amounts, admin_amounts, sales_ratios, admin_ratios)):
        if sales_ratio <= admin_ratio:
            # 销售费用占比较小，放在上方
            bottom_amounts.append(admin_amt)
            top_amounts.append(sales_amt)
            bottom_ratios.append(admin_ratio)
            top_ratios.append(sales_ratio)
            bottom_types.append('管理费用')
            top_types.append('销售费用')
            bottom_colors.append('#E74C3C')  # 红色
            top_colors.append('#4A90E2')     # 蓝色
        else:
            # 管理费用占比较小，放在上方
            bottom_amounts.append(sales_amt)
            top_amounts.append(admin_amt)
            bottom_ratios.append(sales_ratio)
            top_ratios.append(admin_ratio)
            bottom_types.append('销售费用')
            top_types.append('管理费用')
            bottom_colors.append('#4A90E2')  # 蓝色
            top_colors.append('#E74C3C')     # 红色
    
    # 生成显示文本
    for i, (amount, ratio) in enumerate(zip(bottom_amounts, bottom_ratios)):
        if amount > 0:
            if ratio >= 5:
                bottom_text.append(f'¥{amount:,.0f}<br>({ratio:.1f}%)')
            else:
                bottom_text.append(f'{ratio:.1f}%')
        else:
            bottom_text.append('')
    
    for i, (amount, ratio) in enumerate(zip(top_amounts, top_ratios)):
        if amount > 0:
            if ratio >= 5:
                top_text.append(f'¥{amount:,.0f}<br>({ratio:.1f}%)')
            else:
                top_text.append(f'{ratio:.1f}%')
        else:
            top_text.append('')
    
    # 创建层叠柱状图
    fig: go.Figure = go.Figure()
    
    # 添加底部柱状图（占比大的）
    fig.add_trace(go.Bar(
        name='占比较大部分',
        x=subjects,
        y=bottom_amounts,
        marker_color=bottom_colors,
        text=bottom_text,
        textposition='inside',
        textfont=dict(color='white', size=10),
        hovertemplate='<b>%{x}</b><br>%{customdata[1]}: ¥%{y:,.0f}<br>占比: %{customdata[0]:.1f}%<extra></extra>',
        customdata=list(zip(bottom_ratios, bottom_types)),
        showlegend=False
    ))
    
    # 添加顶部柱状图（占比小的）
    fig.add_trace(go.Bar(
        name='占比较小部分',
        x=subjects,
        y=top_amounts,
        marker_color=top_colors,
        text=top_text,
        textposition='inside',
        textfont=dict(color='white', size=10),
        hovertemplate='<b>%{x}</b><br>%{customdata[1]}: ¥%{y:,.0f}<br>占比: %{customdata[0]:.1f}%<extra></extra>',
        customdata=list(zip(top_ratios, top_types)),
        showlegend=False
    ))
    
    # 添加固定的图例
    fig.add_trace(go.Bar(
        name='销售费用',
        x=[None],
        y=[None],
        marker_color='#4A90E2',
        showlegend=True
    ))
    
    fig.add_trace(go.Bar(
        name='管理费用',
        x=[None],
        y=[None],
        marker_color='#E74C3C',
        showlegend=True
    ))
    
    # 设置层叠模式和布局
    fig.update_layout(
        title='主要二级科目费用对比分析（智能层叠 - 占比小的在上方）',
        xaxis_title='二级科目',
        yaxis_title='费用金额（元）',
        barmode='stack',  # 设置为层叠模式
        height=500,
        xaxis_tickangle=-45,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        ),
        showlegend=True,
        font=dict(size=12)
    )
    
    return fig

def create_third_level_stacked_chart(analyzer: FinancialAnalyzer) -> go.Figure:
    """创建三级科目层叠柱状图（使用聚合数据）"""
    third_level_aggregated: pd.DataFrame = analyzer.get_third_level_aggregated_summary()
    if len(third_level_aggregated) == 0:
        return go.Figure()
    
    # 获取主要的二级科目（按总金额排序前6个，避免图表过于复杂）
    subject_totals: pd.Series = third_level_aggregated.groupby('二级科目标准')['总金额'].sum().sort_values(ascending=False)
    top_subjects: List[str] = subject_totals.head(6).index.tolist()
    
    # 筛选数据
    filtered_data: pd.DataFrame = third_level_aggregated[third_level_aggregated['二级科目标准'].isin(top_subjects)]
    
    fig: go.Figure = go.Figure()
    
    # 为每个三级科目创建层叠图
    colors: List[str] = px.colors.qualitative.Set3
    
    # 获取所有三级科目用于图例
    all_third_levels: List[str] = filtered_data['三级科目'].unique().tolist()
    
    for i, third_level in enumerate(all_third_levels):
        third_data: pd.DataFrame = filtered_data[filtered_data['三级科目'] == third_level]
        
        # 创建完整的x轴数据，确保所有二级科目都有数据点
        x_data: List[str] = []
        y_data: List[float] = []
        hover_text: List[str] = []
        
        for subject in top_subjects:
            subject_data: pd.DataFrame = third_data[third_data['二级科目标准'] == subject]
            x_data.append(subject)
            if len(subject_data) > 0:
                amount = subject_data['总金额'].iloc[0]
                ratio = subject_data['占比(%)'].iloc[0]
                y_data.append(amount)
                hover_text.append(f'{third_level}<br>二级科目: {subject}<br>金额: ¥{amount:,.0f}<br>占比: {ratio:.1f}%')
            else:
                y_data.append(0)
                hover_text.append(f'{third_level}<br>二级科目: {subject}<br>金额: ¥0<br>占比: 0%')
        
        fig.add_trace(go.Bar(
            name=third_level,
            x=x_data,
            y=y_data,
            marker_color=colors[i % len(colors)],
            hovertemplate='%{customdata}<extra></extra>',
            customdata=hover_text
        ))
    
    fig.update_layout(
        title='主要二级科目下三级科目构成分析（层叠柱状图）',
        xaxis_title='二级科目',
        yaxis_title='费用金额（元）',
        barmode='stack',
        height=500,
        xaxis_tickangle=-45,
        legend=dict(
            orientation="v",
            yanchor="top",
            y=1,
            xanchor="left",
            x=1.02
        )
    )
    
    return fig

def create_subject_category_pie_chart(analyzer: FinancialAnalyzer, selected_month: str = '全部月份') -> go.Figure:
    """创建二级科目分类饼图（支持月度筛选）"""
    # 根据月份筛选获取数据
    if selected_month == '全部月份':
        summary: pd.DataFrame = analyzer.get_subject_summary()
        title_suffix = "（全年数据）"
    else:
        # 按指定月份筛选数据
        if analyzer.combined_df is None or len(analyzer.combined_df) == 0:
            return go.Figure()
        
        # 过滤指定月份的数据
        filtered_df = analyzer.get_filtered_data_for_analysis()
        monthly_df = filtered_df[filtered_df['月份中文'] == selected_month]
        
        if len(monthly_df) == 0:
            return go.Figure().add_annotation(
                text=f"{selected_month}暂无数据",
                xref="paper", yref="paper",
                x=0.5, y=0.5, xanchor='center', yanchor='middle',
                showarrow=False
            )
        
        # 按二级科目和费用大类汇总月度数据
        if '费用大类' in monthly_df.columns:
            summary = monthly_df.groupby(['二级科目标准', '费用大类']).agg({
                '借方': ['sum', 'count', 'mean']
            }).round(2)
            summary.columns = ['总金额', '交易次数', '平均金额']
            summary = summary.reset_index()
            
            # 计算占比
            total_amount = summary['总金额'].sum()
            summary['占比(%)'] = (summary['总金额'] / total_amount * 100).round(1)
            summary['科目显示名称'] = summary['费用大类'] + '-' + summary['二级科目标准']
        else:
            return go.Figure().add_annotation(
                text=f"数据中缺少费用大类信息",
                xref="paper", yref="paper",
                x=0.5, y=0.5, xanchor='center', yanchor='middle',
                showarrow=False
            )
        
        title_suffix = f"（{selected_month}）"
    
    if len(summary) == 0:
        return go.Figure()
    
    # 安全检查费用大类字段是否存在
    if '费用大类' not in summary.columns:
        # 如果没有费用大类字段，创建一个简单的科目总金额饼图
        fig: go.Figure = go.Figure(data=[go.Pie(
            labels=['总费用'],
            values=[summary['总金额'].sum()],
            marker_colors=['#4ECDC4'],
            textinfo='label+percent+value',
            texttemplate='%{label}<br>¥%{value:,.0f}',
            hovertemplate='<b>%{label}</b><br>金额: ¥%{value:,.0f}<extra></extra>'
        )])
        
        fig.update_layout(
            title=f'费用构成分析{title_suffix}（数据中缺少费用大类信息）',
            height=400
        )
        return fig
    
    try:
        # 按费用大类分组
        category_summary: pd.DataFrame = summary.groupby('费用大类')['总金额'].sum().reset_index()
        
        colors: List[str] = ['#FF6B6B' if cat == '销售费用' else '#4ECDC4' for cat in category_summary['费用大类']]
        
        fig: go.Figure = go.Figure(data=[go.Pie(
            labels=category_summary['费用大类'],
            values=category_summary['总金额'],
            marker_colors=colors,
            textinfo='label+percent+value',
            texttemplate='%{label}<br>¥%{value:,.0f}<br>(%{percent})',
            hovertemplate='<b>%{label}</b><br>金额: ¥%{value:,.0f}<br>占比: %{percent}<extra></extra>'
        )])
        
        fig.update_layout(
            title=f'费用大类构成分析{title_suffix}',
            height=400
        )
        
        return fig
    except Exception as e:
        # 发生错误时返回空图表
        return go.Figure().add_annotation(
            text=f"费用大类分析异常: {e}",
            xref="paper", yref="paper",
            x=0.5, y=0.5, xanchor='center', yanchor='middle',
            showarrow=False
        )

def create_subject_trend_chart(analyzer: FinancialAnalyzer) -> go.Figure:
    """创建二级科目趋势图表（含下月预测）"""
    if analyzer.combined_df is None or len(analyzer.combined_df) == 0:
        return go.Figure()
    
    # 使用统一的过滤逻辑，并确保借方金额有效
    filtered_df: pd.DataFrame = analyzer.get_filtered_data_for_analysis()
    filtered_df = filtered_df[filtered_df['借方'] > 0]
    
    if len(filtered_df) == 0:
        return go.Figure()
    
    # 获取主要科目（按总金额排序前8名，并过滤掉名称异常的科目）
    subject_totals: pd.Series = filtered_df.groupby('二级科目标准')['借方'].sum().sort_values(ascending=False)
    
    # 进一步过滤科目名称，确保都是有效的科目
    valid_subjects: List[str] = []
    for subject in subject_totals.index:
        if (subject and 
            isinstance(subject, str) and 
            len(subject.strip()) > 0 and 
            not subject.strip().lower() in ['nan', 'null', 'none', '合计', '小计', '总计']):
            valid_subjects.append(subject)
        if len(valid_subjects) >= 8:  # 最多取8个科目
            break
    
    if len(valid_subjects) == 0:
        return go.Figure()
    
    fig: go.Figure = go.Figure()
    
    colors: List[str] = px.colors.qualitative.Set3
    insufficient_data_subjects: List[str] = []  # 记录数据不足的科目
    
    # 月份顺序映射
    month_order: List[str] = ['1月', '2月', '3月', '4月', '5月', '6月', 
                  '7月', '8月', '9月', '10月', '11月', '12月']
    month_to_num = {month: i+1 for i, month in enumerate(month_order)}
    
    for i, subject in enumerate(valid_subjects):
        subject_data: pd.DataFrame = filtered_df[filtered_df['二级科目标准'] == subject]
        if len(subject_data) > 0:
            monthly_data: pd.DataFrame = subject_data.groupby('月份中文')['借方'].sum().reset_index()
            
            # 确保月份顺序正确
            monthly_data['月份中文'] = pd.Categorical(monthly_data['月份中文'], 
                                                categories=month_order, ordered=True)
            monthly_data = monthly_data.sort_values('月份中文')
            
            # 确保科目名称不为空
            display_name: str = subject if subject and len(subject.strip()) > 0 else f"科目{i+1}"
            
            # 添加历史数据线
            fig.add_trace(go.Scatter(
                x=monthly_data['月份中文'],
                y=monthly_data['借方'],
                mode='lines+markers',
                name=display_name,
                line=dict(color=colors[i % len(colors)], width=3),
                marker=dict(size=8),
                hovertemplate=f'<b>{display_name}</b><br>月份: %{{x}}<br>金额: ¥%{{y:,.0f}}<extra></extra>'
            ))
            
            # 预测下个月
            if len(monthly_data) >= 2:
                # 获取数值型月份用于回归计算
                monthly_data_with_num = monthly_data.copy()
                monthly_data_with_num['月份数值'] = monthly_data_with_num['月份中文'].map(month_to_num)
                
                # 简单线性趋势预测
                x_vals = monthly_data_with_num['月份数值'].tolist()
                y_vals = monthly_data_with_num['借方'].tolist()
                
                # 计算线性回归系数
                n = len(x_vals)
                sum_x = sum(x_vals)
                sum_y = sum(y_vals)
                sum_xy = sum(x * y for x, y in zip(x_vals, y_vals))
                sum_x2 = sum(x * x for x in x_vals)
                
                # 线性回归公式：y = ax + b
                if n * sum_x2 - sum_x * sum_x != 0:
                    a = (n * sum_xy - sum_x * sum_y) / (n * sum_x2 - sum_x * sum_x)
                    b = (sum_y - a * sum_x) / n
                    
                    # 预测下一个月
                    last_month_num = max(x_vals)
                    predict_x = last_month_num + 1  # 用于回归计算的x值
                    
                    # 处理跨年情况（显示名称）
                    if predict_x > 12:
                        next_month_name = "次年1月"
                    else:
                        next_month_name = month_order[predict_x - 1]
                    
                    predicted_value = a * predict_x + b
                    # 确保预测值不为负数
                    predicted_value = max(predicted_value, 0)
                    
                    # 添加预测点
                    fig.add_trace(go.Scatter(
                        x=[next_month_name],
                        y=[predicted_value],
                        mode='markers',
                        name=f'{display_name}(预测)',
                        marker=dict(
                            size=12,
                            color=colors[i % len(colors)],
                            symbol='diamond',
                            line=dict(width=2, color='white')
                        ),
                        hovertemplate=f'<b>{display_name} (预测)</b><br>月份: %{{x}}<br>预测金额: ¥%{{y:,.0f}}<br><i>基于线性趋势预测</i><extra></extra>',
                        showlegend=False
                    ))
                    
                    # 添加预测连接线
                    last_month_name = monthly_data['月份中文'].iloc[-1]
                    last_amount = monthly_data['借方'].iloc[-1]
                    
                    fig.add_trace(go.Scatter(
                        x=[last_month_name, next_month_name],
                        y=[last_amount, predicted_value],
                        mode='lines',
                        line=dict(
                            color=colors[i % len(colors)],
                            width=2,
                            dash='dash'
                        ),
                        hovertemplate='预测连接线<extra></extra>',
                        showlegend=False
                    ))
            else:
                # 数据不足，记录科目名称
                insufficient_data_subjects.append(display_name)
    
    # 设置图表标题
    title = '主要二级科目月度趋势分析'
    if insufficient_data_subjects:
        title += f'<br><sub>⚠️ 数据不足无法预测: {", ".join(insufficient_data_subjects)}</sub>'
    else:
        title += '<br><sub>💎 钻石符号为下月预测值（基于线性趋势）</sub>'
    
    fig.update_layout(
        title=title,
        xaxis_title='月份',
        yaxis_title='费用金额（元）',
        height=500,
        hovermode='x unified',
        legend=dict(
            orientation="v",
            yanchor="top",
            y=1,
            xanchor="left",
            x=1.02
        )
    )
    
    return fig

def create_total_amount_trend_chart(analyzer: FinancialAnalyzer) -> go.Figure:
    """创建总金额月度趋势图（含预测）"""
    if analyzer.combined_df is None or len(analyzer.combined_df) == 0:
        return go.Figure()
    
    # 使用统一的过滤逻辑
    filtered_df: pd.DataFrame = analyzer.get_filtered_data_for_analysis()
    filtered_df = filtered_df[filtered_df['借方'] > 0]
    
    if len(filtered_df) == 0:
        return go.Figure()
    
    # 按月汇总所有科目的总金额
    monthly_total: pd.DataFrame = filtered_df.groupby('月份中文')['借方'].sum().reset_index()
    
    # 月份顺序映射
    month_order: List[str] = ['1月', '2月', '3月', '4月', '5月', '6月', 
                  '7月', '8月', '9月', '10月', '11月', '12月']
    month_to_num = {month: i+1 for i, month in enumerate(month_order)}
    
    # 确保月份顺序正确
    monthly_total['月份中文'] = pd.Categorical(monthly_total['月份中文'], 
                                        categories=month_order, ordered=True)
    monthly_total = monthly_total.sort_values('月份中文')
    
    fig: go.Figure = go.Figure()
    
    # 添加历史总金额线
    fig.add_trace(go.Scatter(
        x=monthly_total['月份中文'],
        y=monthly_total['借方'],
        mode='lines+markers',
        name='总金额',
        line=dict(color='#2E86AB', width=4),
        marker=dict(size=10, color='#2E86AB'),
        hovertemplate='<b>总金额趋势</b><br>月份: %{x}<br>金额: ¥%{y:,.0f}<extra></extra>'
    ))
    
    # 预测下个月总金额
    if len(monthly_total) >= 2:
        # 获取数值型月份用于回归计算
        monthly_total_with_num = monthly_total.copy()
        monthly_total_with_num['月份数值'] = monthly_total_with_num['月份中文'].map(month_to_num)
        
        # 简单线性趋势预测
        x_vals = monthly_total_with_num['月份数值'].tolist()
        y_vals = monthly_total_with_num['借方'].tolist()
        
        # 计算线性回归系数
        n = len(x_vals)
        sum_x = sum(x_vals)
        sum_y = sum(y_vals)
        sum_xy = sum(x * y for x, y in zip(x_vals, y_vals))
        sum_x2 = sum(x * x for x in x_vals)
        
        # 线性回归公式：y = ax + b
        if n * sum_x2 - sum_x * sum_x != 0:
            a = (n * sum_xy - sum_x * sum_y) / (n * sum_x2 - sum_x * sum_x)
            b = (sum_y - a * sum_x) / n
            
            # 预测下一个月
            last_month_num = max(x_vals)
            predict_x = last_month_num + 1  # 用于回归计算的x值
            
            # 处理跨年情况（显示名称）
            if predict_x > 12:
                next_month_name = "次年1月"
            else:
                next_month_name = month_order[predict_x - 1]
            
            predicted_value = a * predict_x + b
            # 确保预测值不为负数
            predicted_value = max(predicted_value, 0)
            
            # 添加预测点
            fig.add_trace(go.Scatter(
                x=[next_month_name],
                y=[predicted_value],
                mode='markers',
                name='预测总金额',
                marker=dict(
                    size=16,
                    color='#F23A2E',
                    symbol='star',
                    line=dict(width=2, color='white')
                ),
                hovertemplate='<b>总金额预测</b><br>月份: %{x}<br>预测金额: ¥%{y:,.0f}<br><i>基于历史趋势预测</i><extra></extra>'
            ))
            
            # 添加预测连接线
            last_month_name = monthly_total['月份中文'].iloc[-1]
            last_amount = monthly_total['借方'].iloc[-1]
            
            fig.add_trace(go.Scatter(
                x=[last_month_name, next_month_name],
                y=[last_amount, predicted_value],
                mode='lines',
                line=dict(
                    color='#F23A2E',
                    width=3,
                    dash='dash'
                ),
                hovertemplate='预测连接线<extra></extra>',
                showlegend=False
            ))
            
            # 添加预测说明文本
            fig.add_annotation(
                x=next_month_name,
                y=predicted_value,
                text=f"预测: ¥{predicted_value:,.0f}",
                showarrow=True,
                arrowhead=2,
                arrowcolor='#F23A2E',
                arrowwidth=2,
                bgcolor='rgba(242, 58, 46, 0.1)',
                bordercolor='#F23A2E',
                borderwidth=1
            )
    
    # 添加统计信息
    avg_amount = monthly_total['借方'].mean()
    max_amount = monthly_total['借方'].max()
    min_amount = monthly_total['借方'].min()
    
    # 计算变异系数
    std_amount = monthly_total['借方'].std()
    cv = std_amount / avg_amount if avg_amount > 0 else 0
    
    # 动态确定图表标题
    if cv < 0.2:
        trend_status = "📈 总金额趋势相对稳定"
    elif cv < 0.4:
        trend_status = "📊 总金额存在一定波动"
    else:
        trend_status = "⚠️ 总金额波动较大，需要关注"
    
    fig.update_layout(
        title=f'{trend_status}<br><sub>月均: ¥{avg_amount:,.0f} | 最高: ¥{max_amount:,.0f} | 最低: ¥{min_amount:,.0f} | 变异系数: {cv:.3f}</sub>',
        xaxis_title='月份',
        yaxis_title='总金额（元）',
        height=500,
        hovermode='x unified',
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        ),
        # 添加背景色区分
        plot_bgcolor='rgba(240, 248, 255, 0.3)'
    )
    
    return fig

def create_detailed_subject_pie_chart(analyzer: FinancialAnalyzer, selected_month: str = '全部月份') -> go.Figure:
    """创建详细的二级科目饼图（支持月度筛选）"""
    
    # 根据月份筛选获取数据
    if selected_month == '全部月份':
        summary: pd.DataFrame = analyzer.get_subject_summary()
        title_suffix = "（全年数据）"
    else:
        # 按指定月份筛选数据
        if analyzer.combined_df is None or len(analyzer.combined_df) == 0:
            return go.Figure()
        
        # 过滤指定月份的数据
        filtered_df = analyzer.get_filtered_data_for_analysis()
        monthly_df = filtered_df[filtered_df['月份中文'] == selected_month]
        
        if len(monthly_df) == 0:
            return go.Figure().add_annotation(
                text=f"{selected_month}暂无数据",
                xref="paper", yref="paper",
                x=0.5, y=0.5, xanchor='center', yanchor='middle',
                showarrow=False
            )
        
        # 按二级科目和费用大类汇总月度数据
        if '费用大类' in monthly_df.columns:
            summary = monthly_df.groupby(['二级科目标准', '费用大类']).agg({
                '借方': ['sum', 'count', 'mean']
            }).round(2)
            summary.columns = ['总金额', '交易次数', '平均金额']
            summary = summary.reset_index()
            
            # 计算占比
            total_amount = summary['总金额'].sum()
            summary['占比(%)'] = (summary['总金额'] / total_amount * 100).round(1)
            summary['科目显示名称'] = summary['费用大类'] + '-' + summary['二级科目标准']
            summary = summary.sort_values('总金额', ascending=False)
        else:
            # 如果没有费用大类，直接按二级科目汇总
            summary = monthly_df.groupby('二级科目标准').agg({
                '借方': ['sum', 'count', 'mean']
            }).round(2)
            summary.columns = ['总金额', '交易次数', '平均金额']
            summary = summary.reset_index()
            
            # 计算占比
            total_amount = summary['总金额'].sum()
            summary['占比(%)'] = (summary['总金额'] / total_amount * 100).round(1)
            summary['科目显示名称'] = summary['二级科目标准']
            summary = summary.sort_values('总金额', ascending=False)
        
        title_suffix = f"（{selected_month}）"
    
    if len(summary) == 0:
        return go.Figure()
    
    # 取前8个科目，其余归为"其他"（月度数据通常科目较少，显示8个即可）
    display_count = 8 if selected_month != '全部月份' else 10
    top_subjects: pd.DataFrame = summary.head(display_count)
    others_sum: float = summary.iloc[display_count:]['总金额'].sum() if len(summary) > display_count else 0
    
    labels: List[str] = top_subjects['科目显示名称'].tolist()
    values: List[float] = top_subjects['总金额'].tolist()
    
    if others_sum > 0:
        labels.append('其他')
        values.append(others_sum)
    
    fig: go.Figure = go.Figure(data=[go.Pie(
        labels=labels,
        values=values,
        textinfo='label+percent',
        textposition='outside',  # 改为outside确保标签显示在饼图外部
        textfont=dict(size=11),  # 设置合适的字体大小
        marker_colors=px.colors.qualitative.Set3,
        hovertemplate='<b>%{label}</b><br>金额: ¥%{value:,.0f}<br>占比: %{percent}<extra></extra>',
        pull=[0.05 if i < 3 else 0 for i in range(len(labels))]  # 突出显示前3个科目
    )])
    
    fig.update_layout(
        title=f'二级科目详细构成分析{title_suffix}',
        height=500,
        margin=dict(l=50, r=50, t=80, b=50),
        font=dict(size=12)
    )
    
    return fig 

def create_monthly_comparison_chart(analyzer: FinancialAnalyzer) -> go.Figure:
    """创建月度费用对比双柱图（销售费用vs管理费用）"""
    monthly_data = analyzer.get_monthly_category_data()
    
    if len(monthly_data) == 0:
        return go.Figure().add_annotation(
            text="暂无月度数据",
            xref="paper", yref="paper",
            x=0.5, y=0.5, xanchor='center', yanchor='middle',
            showarrow=False
        )
    
    month_order = ['1月', '2月', '3月', '4月', '5月', '6月', 
                   '7月', '8月', '9月', '10月', '11月', '12月']
    
    sales_amounts = []
    admin_amounts = []
    
    for month in month_order:
        month_data = monthly_data[monthly_data['月份中文'] == month]
        sales_data = month_data[month_data['费用大类'] == '销售费用']
        admin_data = month_data[month_data['费用大类'] == '管理费用']
        
        sales_amounts.append(float(sales_data['借方'].iloc[0]) if len(sales_data) > 0 else 0.0)
        admin_amounts.append(float(admin_data['借方'].iloc[0]) if len(admin_data) > 0 else 0.0)
    
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        name='销售费用',
        x=month_order,
        y=sales_amounts,
        marker_color='#4A90E2',
        text=[f'¥{v:,.0f}' if v > 0 else '' for v in sales_amounts],
        textposition='inside',
        hovertemplate='<b>销售费用</b><br>月份: %{x}<br>金额: ¥%{y:,.0f}<extra></extra>'
    ))
    
    fig.add_trace(go.Bar(
        name='管理费用',
        x=month_order,
        y=admin_amounts,
        marker_color='#E74C3C',
        text=[f'¥{v:,.0f}' if v > 0 else '' for v in admin_amounts],
        textposition='inside',
        hovertemplate='<b>管理费用</b><br>月份: %{x}<br>金额: ¥%{y:,.0f}<extra></extra>'
    ))
    
    fig.update_layout(
        title='月度费用对比分析（销售费用 vs 管理费用）',
        xaxis_title='月份',
        yaxis_title='费用金额（元）',
        barmode='group',
        height=500,
        xaxis_tickangle=-45,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        ),
        plot_bgcolor='rgba(240, 248, 255, 0.3)'
    )
    
    return fig

def create_category_donut_chart(analyzer: FinancialAnalyzer) -> go.Figure:
    """创建费用占比环形图"""
    category_totals = analyzer.get_category_totals()
    
    sales_total = category_totals.get('销售费用', 0.0)
    admin_total = category_totals.get('管理费用', 0.0)
    
    if sales_total == 0 and admin_total == 0:
        return go.Figure().add_annotation(
            text="暂无费用数据",
            xref="paper", yref="paper",
            x=0.5, y=0.5, xanchor='center', yanchor='middle',
            showarrow=False
        )
    
    labels = ['销售费用', '管理费用']
    values = [sales_total, admin_total]
    colors = ['#4A90E2', '#E74C3C']
    
    fig = go.Figure(data=[go.Pie(
        labels=labels,
        values=values,
        marker_colors=colors,
        textinfo='label+percent+value',
        texttemplate='%{label}<br>¥%{value:,.0f}<br>(%{percent})',
        hovertemplate='<b>%{label}</b><br>金额: ¥%{value:,.0f}<br>占比: %{percent}<extra></extra>',
        hole=0.4,
        pull=[0.05, 0.05]
    )])
    
    fig.update_layout(
        title='费用大类占比分析（环形图）',
        height=450,
        annotations=[dict(
            text='费用构成',
            x=0.5, y=0.5,
            font_size=16,
            showarrow=False
        )]
    )
    
    return fig

def create_department_rank_chart(analyzer: FinancialAnalyzer) -> go.Figure:
    """创建部门费用排行横向条形图"""
    dept_summary = analyzer.get_department_summary()
    
    if len(dept_summary) == 0:
        return go.Figure().add_annotation(
            text="暂无部门数据",
            xref="paper", yref="paper",
            x=0.5, y=0.5, xanchor='center', yanchor='middle',
            showarrow=False
        )
    
    dept_totals = dept_summary.groupby('部门')['总金额'].sum().reset_index()
    dept_totals = dept_totals.sort_values('总金额', ascending=True)
    
    colors = px.colors.qualitative.Set3
    
    fig = go.Figure(go.Bar(
        x=dept_totals['总金额'],
        y=dept_totals['部门'],
        orientation='h',
        marker_color=[colors[i % len(colors)] for i in range(len(dept_totals))],
        text=[f'¥{v:,.0f}' for v in dept_totals['总金额']],
        textposition='auto',
        hovertemplate='<b>%{y}</b><br>总金额: ¥%{x:,.0f}<extra></extra>'
    ))
    
    fig.update_layout(
        title='各部门费用排名分析',
        xaxis_title='费用金额（元）',
        yaxis_title='部门',
        height=500,
        plot_bgcolor='rgba(240, 248, 255, 0.3)'
    )
    
    return fig

def create_department_treemap(analyzer: FinancialAnalyzer) -> go.Figure:
    """创建部门费用占比树状图"""
    dept_summary = analyzer.get_department_summary()
    
    if len(dept_summary) == 0:
        return go.Figure().add_annotation(
            text="暂无部门数据",
            xref="paper", yref="paper",
            x=0.5, y=0.5, xanchor='center', yanchor='middle',
            showarrow=False
        )
    
    dept_summary['部门-科目'] = dept_summary['部门'] + ' - ' + dept_summary['费用大类']
    
    fig = px.treemap(
        dept_summary,
        path=['部门', '费用大类'],
        values='总金额',
        color='总金额',
        color_continuous_scale='Blues',
        hover_data={
            '总金额': ':,.0f',
            '交易次数': True,
            '占比(%)': True
        }
    )
    
    fig.update_layout(
        title='各部门费用占比树状图',
        height=500
    )
    
    fig.update_traces(
        texttemplate='%{label}<br>¥%{value:,.0f}',
        textposition='middle center'
    )
    
    return fig

def create_department_subject_heatmap(analyzer: FinancialAnalyzer) -> go.Figure:
    """创建部门-科目费用热力图"""
    heatmap_data = analyzer.get_department_subject_heatmap_data()
    
    if len(heatmap_data) == 0:
        return go.Figure().add_annotation(
            text="暂无部门-科目数据",
            xref="paper", yref="paper",
            x=0.5, y=0.5, xanchor='center', yanchor='middle',
            showarrow=False
        )
    
    fig = go.Figure(data=go.Heatmap(
        z=heatmap_data.values,
        x=heatmap_data.columns,
        y=heatmap_data.index,
        colorscale='Blues',
        hoverongaps=False,
        hovertemplate='<b>部门: %{y}</b><br><b>科目: %{x}</b><br>金额: ¥%{z:,.0f}<extra></extra>'
    ))
    
    fig.update_layout(
        title='部门-科目费用热力图',
        xaxis_title='二级科目',
        yaxis_title='部门',
        height=500,
        xaxis_tickangle=-45
    )
    
    return fig

def create_trend_prediction_chart(analyzer: FinancialAnalyzer, forecast_months: int = 3) -> go.Figure:
    """创建趋势预测折线图（带置信区间）"""
    monthly_data = analyzer.get_monthly_trend_for_prediction()
    
    if len(monthly_data) < 2:
        return go.Figure().add_annotation(
            text="数据不足，无法进行预测（至少需要2个月数据）",
            xref="paper", yref="paper",
            x=0.5, y=0.5, xanchor='center', yanchor='middle',
            showarrow=False
        )
    
    x_vals = monthly_data['月份数值'].tolist()
    y_vals = monthly_data['总金额'].tolist()
    month_labels = monthly_data['月份'].tolist()
    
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
    
    all_x = month_labels + future_labels
    all_history_y = y_vals + [None] * forecast_months
    all_pred_y = [None] * len(month_labels) + future_y
    all_lower = [None] * len(month_labels) + lower_bound
    all_upper = [None] * len(month_labels) + upper_bound
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=all_x,
        y=all_history_y,
        mode='lines+markers',
        name='历史数据',
        line=dict(color='#2E86AB', width=3),
        marker=dict(size=10, color='#2E86AB'),
        hovertemplate='<b>历史数据</b><br>月份: %{x}<br>金额: ¥%{y:,.0f}<extra></extra>'
    ))
    
    fig.add_trace(go.Scatter(
        x=all_x,
        y=all_pred_y,
        mode='lines+markers',
        name='预测值',
        line=dict(color='#F23A2E', width=3, dash='dash'),
        marker=dict(size=12, color='#F23A2E', symbol='diamond'),
        hovertemplate='<b>预测值</b><br>月份: %{x}<br>金额: ¥%{y:,.0f}<extra></extra>'
    ))
    
    fig.add_trace(go.Scatter(
        x=all_x + all_x[::-1],
        y=all_upper + all_lower[::-1],
        fill='toself',
        fillcolor='rgba(242, 58, 46, 0.2)',
        line=dict(color='rgba(255,255,255,0)'),
        name='95%置信区间',
        hoverinfo='skip'
    ))
    
    fig.update_layout(
        title=f'费用趋势预测（未来{forecast_months}个月）<br><sub>基于线性回归预测，阴影区域为95%置信区间</sub>',
        xaxis_title='月份',
        yaxis_title='总金额（元）',
        height=500,
        hovermode='x unified',
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        ),
        plot_bgcolor='rgba(240, 248, 255, 0.3)'
    )
    
    return fig

def create_seasonality_chart(analyzer: FinancialAnalyzer) -> go.Figure:
    """创建季节性分析图表"""
    monthly_data = analyzer.get_monthly_trend_for_prediction()
    
    if len(monthly_data) == 0:
        return go.Figure().add_annotation(
            text="暂无月度数据",
            xref="paper", yref="paper",
            x=0.5, y=0.5, xanchor='center', yanchor='middle',
            showarrow=False
        )
    
    avg_amount = monthly_data['总金额'].mean()
    monthly_data['偏离均值(%)'] = ((monthly_data['总金额'] - avg_amount) / avg_amount * 100).round(1)
    
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        x=monthly_data['月份'],
        y=monthly_data['偏离均值(%)'],
        marker_color=['#2E86AB' if x >= 0 else '#E74C3C' for x in monthly_data['偏离均值(%)']],
        text=[f'{x:+.1f}%' for x in monthly_data['偏离均值(%)']],
        textposition='auto',
        hovertemplate='<b>%{x}</b><br>偏离均值: %{y:+.1f}%<extra></extra>'
    ))
    
    fig.add_hline(y=0, line_dash="solid", line_color="gray")
    
    high_season_threshold = 15
    low_season_threshold = -15
    
    high_seasons = monthly_data[monthly_data['偏离均值(%)'] > high_season_threshold]['月份'].tolist()
    low_seasons = monthly_data[monthly_data['偏离均值(%)'] < low_season_threshold]['月份'].tolist()
    
    title_parts = ['季节性分析（各月费用偏离均值）']
    if high_seasons:
        title_parts.append(f'<sub>旺季: {", ".join(high_seasons)}</sub>')
    if low_seasons:
        title_parts.append(f'<sub>淡季: {", ".join(low_seasons)}</sub>')
    
    fig.update_layout(
        title='<br>'.join(title_parts),
        xaxis_title='月份',
        yaxis_title='偏离均值百分比（%）',
        height=450,
        plot_bgcolor='rgba(240, 248, 255, 0.3)'
    )
    
    return fig

def create_anomaly_scatter_chart(analyzer: FinancialAnalyzer) -> go.Figure:
    """创建带异常点标记的散点图"""
    all_records = analyzer.get_all_records_for_anomaly()
    
    if len(all_records) == 0:
        return go.Figure().add_annotation(
            text="暂无数据",
            xref="paper", yref="paper",
            x=0.5, y=0.5, xanchor='center', yanchor='middle',
            showarrow=False
        )
    
    subject_means = all_records.groupby('二级科目标准')['借方'].mean()
    subject_stds = all_records.groupby('二级科目标准')['借方'].std()
    
    def is_anomaly(row):
        subject = row['二级科目标准']
        amount = row['借方']
        mean = subject_means.get(subject, amount)
        std = subject_stds.get(subject, 0)
        if std == 0:
            return False
        z_score = abs((amount - mean) / std)
        return z_score > 2
    
    all_records['是否异常'] = all_records.apply(is_anomaly, axis=1)
    
    normal_data = all_records[~all_records['是否异常']]
    anomaly_data = all_records[all_records['是否异常']]
    
    month_order = ['1月', '2月', '3月', '4月', '5月', '6月', 
                   '7月', '8月', '9月', '10月', '11月', '12月']
    all_records['月份'] = pd.Categorical(all_records['月份中文'], categories=month_order, ordered=True)
    all_records['月份数值'] = all_records['月份'].cat.codes + 1
    
    normal_data = all_records[~all_records['是否异常']]
    anomaly_data = all_records[all_records['是否异常']]
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=normal_data['月份中文'],
        y=normal_data['借方'],
        mode='markers',
        name='正常记录',
        marker=dict(color='#2E86AB', size=8, opacity=0.6),
        hovertemplate='<b>正常记录</b><br>月份: %{x}<br>金额: ¥%{y:,.0f}<br>科目: %{customdata[0]}<br>部门: %{customdata[1]}<extra></extra>',
        customdata=normal_data[['二级科目标准', '部门']].values
    ))
    
    fig.add_trace(go.Scatter(
        x=anomaly_data['月份中文'],
        y=anomaly_data['借方'],
        mode='markers',
        name='异常记录',
        marker=dict(color='#F23A2E', size=12, symbol='x', line=dict(width=2)),
        hovertemplate='<b>异常记录</b><br>月份: %{x}<br>金额: ¥%{y:,.0f}<br>科目: %{customdata[0]}<br>部门: %{customdata[1]}<extra></extra>',
        customdata=anomaly_data[['二级科目标准', '部门']].values
    ))
    
    fig.update_layout(
        title=f'费用异常检测散点图<br><sub>共检测到 {len(anomaly_data)} 条异常记录（Z-score > 2）</sub>',
        xaxis_title='月份',
        yaxis_title='费用金额（元）',
        height=500,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        ),
        plot_bgcolor='rgba(240, 248, 255, 0.3)'
    )
    
    return fig

def create_volatility_alert_chart(analyzer: FinancialAnalyzer) -> go.Figure:
    """创建费用波动预警图表"""
    monthly_data = analyzer.get_monthly_trend_for_prediction()
    
    if len(monthly_data) < 2:
        return go.Figure().add_annotation(
            text="数据不足，无法分析波动",
            xref="paper", yref="paper",
            x=0.5, y=0.5, xanchor='center', yanchor='middle',
            showarrow=False
        )
    
    monthly_data = monthly_data.sort_values('月份数值')
    monthly_data['环比变化(%)'] = monthly_data['总金额'].pct_change() * 100
    monthly_data['环比变化(%)'] = monthly_data['环比变化(%)'].fillna(0).round(1)
    
    def get_alert_level(change):
        if change > 30:
            return '高风险'
        elif change > 15:
            return '中风险'
        elif change < -20:
            return '低风险（下降）'
        else:
            return '正常'
    
    monthly_data['预警级别'] = monthly_data['环比变化(%)'].apply(get_alert_level)
    
    color_map = {
        '高风险': '#E74C3C',
        '中风险': '#F39C12',
        '低风险（下降）': '#3498DB',
        '正常': '#27AE60'
    }
    
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        x=monthly_data['月份'],
        y=monthly_data['环比变化(%)'],
        marker_color=[color_map.get(level, '#27AE60') for level in monthly_data['预警级别']],
        text=[f'{x:+.1f}%' for x in monthly_data['环比变化(%)']],
        textposition='auto',
        hovertemplate='<b>%{x}</b><br>环比变化: %{y:+.1f}%<br>预警级别: %{customdata}<extra></extra>',
        customdata=monthly_data['预警级别'].values
    ))
    
    fig.add_hline(y=0, line_dash="solid", line_color="gray")
    fig.add_hline(y=15, line_dash="dash", line_color="#F39C12", annotation_text="中风险线(+15%)")
    fig.add_hline(y=30, line_dash="dash", line_color="#E74C3C", annotation_text="高风险线(+30%)")
    fig.add_hline(y=-20, line_dash="dash", line_color="#3498DB", annotation_text="下降预警线(-20%)")
    
    high_alerts = monthly_data[monthly_data['预警级别'] == '高风险']['月份'].tolist()
    medium_alerts = monthly_data[monthly_data['预警级别'] == '中风险']['月份'].tolist()
    
    title_parts = ['费用波动预警分析']
    if high_alerts:
        title_parts.append(f'<sub>高风险月份: {", ".join(high_alerts)}</sub>')
    if medium_alerts:
        title_parts.append(f'<sub>中风险月份: {", ".join(medium_alerts)}</sub>')
    
    fig.update_layout(
        title='<br>'.join(title_parts),
        xaxis_title='月份',
        yaxis_title='环比变化百分比（%）',
        height=500,
        plot_bgcolor='rgba(240, 248, 255, 0.3)'
    )
    
    return fig