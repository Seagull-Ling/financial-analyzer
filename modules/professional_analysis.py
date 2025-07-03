from typing import List, Dict, Any, Union
import streamlit as st
import pandas as pd
from charts import create_subject_comparison_chart, create_subject_category_pie_chart
from financial_analyzer import FinancialAnalyzer


def display_professional_analysis(analyzer: FinancialAnalyzer) -> None:
    """显示专业财务分析页面"""
    st.markdown("## 📊 专业财务分析")

    summary: pd.DataFrame = analyzer.get_subject_summary()
    if len(summary) == 0:
        st.warning("暂无数据进行分析")
        return

    # 保留费用大类信息用于后续分析，合并同名的二级科目
    original_summary = summary.copy()  # 保留原始数据（包含费用大类）
    summary = summary.groupby("二级科目标准").agg({"总金额": "sum", "交易次数": "sum"}).reset_index()
    summary["占比(%)"] = summary["总金额"] / summary["总金额"].sum() * 100
    summary = summary.sort_values(by="总金额", ascending=False)

    # 显示核心指标
    st.markdown("### 📈 核心指标概览")
    col1, col2, col3, col4 = st.columns(4)

    total_amount: float = summary["总金额"].sum()
    total_transactions: int = summary["交易次数"].sum()
    avg_transaction: float = (
        total_amount / total_transactions if total_transactions > 0 else 0
    )

    with col1:
        st.metric("总费用支出", f"¥{total_amount:,.0f}")
    with col2:
        st.metric("总交易笔数", f"{total_transactions:,}")
    with col3:
        st.metric("平均单笔金额", f"¥{avg_transaction:,.0f}")
    with col4:
        st.metric("二级科目数量", f"{len(summary)}")

    # 专业分析表格
    st.markdown("### 🎯 费用科目分析")

    analysis_data: List[Dict[str, str]] = []
    for idx, (_, row) in enumerate(summary.head(10).iterrows(), start=1):
        subject: str = row["二级科目标准"]
        amount: float = row["总金额"]
        analysis: Dict[str, Union[str, float]] = analyzer.get_professional_analysis(
            subject, amount, total_amount
        )

        analysis_data.append(
            {
                "序号": str(idx),
                "二级科目": subject,
                "金额（元）": f"¥{amount:,.0f}",
                "占比(%)": f"{row['占比(%)']:.1f}%",
                "类别": str(analysis["category"]),
                "状态评价": str(analysis["status"]),
                "专业建议": str(analysis["advice"]),
            }
        )

    analysis_df: pd.DataFrame = pd.DataFrame(analysis_data)

    # 为状态评价列添加颜色标记
    def add_status_color(status: str) -> str:
        """为状态添加颜色标记"""
        if status == "正常":
            return f"🟢 {status}"
        elif status == "偏高":
            return f"🟡 {status}"
        elif status == "偏低":
            return f"🔵 {status}"
        else:
            return status

    # 更新状态评价列的显示
    analysis_df["状态评价"] = analysis_df["状态评价"].apply(add_status_color)

    # 显示表格（隐藏索引）
    st.dataframe(analysis_df, use_container_width=True, hide_index=True)

    # 添加状态说明
    st.markdown("### 📝 状态说明")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.success("🟢 正常：费用水平合理")
    with col2:
        st.warning("🟡 偏高：需要重点关注")
    with col3:
        st.info("🔵 偏低：控制良好")

    # 显示主要图表
    st.markdown("### 📊 可视化分析")
    col1, col2 = st.columns(2)

    with col1:
        st.plotly_chart(
            create_subject_comparison_chart(analyzer), use_container_width=True
        )
    with col2:
        st.plotly_chart(
            create_subject_category_pie_chart(analyzer), use_container_width=True
        )

    # 分类汇总分析
    st.markdown("### 📈 分类汇总分析")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### 费用结构评估")
        # 使用原始数据（包含费用大类信息）进行分析
        if '费用大类' in original_summary.columns:
            try:
                sales_total: float = original_summary[
                    original_summary["费用大类"] == "销售费用"
                ]["总金额"].sum()
                admin_total: float = original_summary[
                    original_summary["费用大类"] == "管理费用"
                ]["总金额"].sum()

                if sales_total > 0 and admin_total > 0:
                    sales_ratio: float = sales_total / total_amount * 100
                    admin_ratio: float = admin_total / total_amount * 100

                    st.write(f"• 销售费用占比：{sales_ratio:.1f}%")
                    st.write(f"• 管理费用占比：{admin_ratio:.1f}%")

                    if sales_ratio > 60:
                        st.info("💡 销售费用占比较高，注重市场投入产出效果")
                    elif admin_ratio > 60:
                        st.warning("⚠️ 管理费用占比较高，建议优化运营效率")
                    else:
                        st.success("✅ 费用结构相对均衡")
                else:
                    st.info("数据中缺少完整的费用分类信息")
            except Exception as e:
                st.warning(f"费用结构分析异常: {e}")
        else:
            st.info("数据中缺少费用大类信息，无法进行结构分析")

    with col2:
        st.markdown("#### 重点关注项目")

        # 识别需要重点关注的科目
        high_risk_subjects: List[str] = []
        for _, row in summary.head(5).iterrows():
            subject: str = row["二级科目标准"]
            amount: float = row["总金额"]
            analysis: Dict[str, Union[str, float]] = analyzer.get_professional_analysis(
                subject, amount, total_amount
            )

            if analysis["status"] == "偏高":
                high_risk_subjects.append(f"• {subject}：{analysis['advice']}")

        if high_risk_subjects:
            st.write("需要重点关注的费用项目：")
            for item in high_risk_subjects:
                st.write(item)
        else:
            st.success("✅ 各项费用控制在合理范围内")

        # 提供总体建议
        st.markdown("#### 总体建议")
        st.write("• 建立二级科目预算控制机制")
        st.write("• 定期审核高占比费用项目")
        st.write("• 关注费用趋势变化和异常波动")
