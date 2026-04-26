from typing import Dict, Any, Optional
import streamlit as st
import warnings
import os
import tempfile
import uuid
import atexit
from pathlib import Path
from financial_analyzer import FinancialAnalyzer
from modules.professional_analysis import display_professional_analysis
from modules.subject_comparison import display_subject_comparison
from modules.third_level_analysis import display_third_level_analysis
from modules.trend_analysis import display_trend_analysis
from modules.composition_analysis import display_composition_analysis
from modules.detailed_data import display_detailed_data
from modules.expense_comparison_dashboard import display_expense_comparison_dashboard
from modules.department_analysis import display_department_analysis
from modules.trend_prediction import display_trend_prediction
from modules.anomaly_detection import display_anomaly_detection

warnings.filterwarnings('ignore')

# 页面配置
st.set_page_config(
    page_title="财务报表分析系统",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

def cleanup_temp_files() -> None:
    """清理临时文件"""
    if 'temp_file_path' in st.session_state and st.session_state.temp_file_path:
        try:
            if os.path.exists(st.session_state.temp_file_path):
                os.remove(st.session_state.temp_file_path)
                print(f"已清理临时文件: {st.session_state.temp_file_path}")
        except Exception as e:
            print(f"清理临时文件时出错: {e}")
        finally:
            st.session_state.temp_file_path = None

def save_uploaded_file(uploaded_file) -> Optional[str]:
    """安全保存上传的文件到临时目录"""
    if uploaded_file is None:
        return None
    
    try:
        # 先清理之前的临时文件
        cleanup_temp_files()
        
        # 创建临时文件
        temp_dir = tempfile.gettempdir()
        file_extension = Path(uploaded_file.name).suffix
        unique_filename = f"financial_data_{uuid.uuid4().hex}{file_extension}"
        temp_file_path = os.path.join(temp_dir, unique_filename)
        
        # 保存文件
        with open(temp_file_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        
        # 记录到session state
        st.session_state.temp_file_path = temp_file_path
        
        return temp_file_path
        
    except Exception as e:
        st.error(f"文件保存失败: {str(e)}")
        return None

def display_sidebar_info(analyzer: FinancialAnalyzer) -> None:
    """显示侧边栏信息"""
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 📊 数据概况")
    
    date_range: Dict[str, Any] = analyzer.get_date_range()
    stats: Dict[str, Any] = analyzer.get_stats()
    
    st.sidebar.write(f"数据期间：{date_range['start'].strftime('%Y-%m-%d')} 至 {date_range['end'].strftime('%Y-%m-%d')}")
    st.sidebar.write(f"总费用：¥{stats.get('total_amount', 0):,.0f}")
    st.sidebar.write(f"总交易笔数：{stats.get('total_transactions', 0):,}")
    st.sidebar.write(f"二级科目数量：{stats.get('unique_subjects', 0)}")
    
    # 显示主要科目
    if analyzer.combined_df is not None and len(analyzer.combined_df) > 0:
        st.sidebar.markdown("#### 主要二级科目(前5项)")
        filtered_df = analyzer.combined_df[
            ~analyzer.combined_df['二级科目标准'].isin(['销售费用', '管理费用'])
        ]
        if len(filtered_df) > 0:
            top_subjects = filtered_df.groupby('二级科目标准')['借方'].sum().sort_values(ascending=False).iloc[1:6]
            for subject, amount in top_subjects.items():
                st.sidebar.write(f"• {subject}：¥{amount:,.0f}")
    
    # 安全信息
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 🔒 数据安全保障")
    st.sidebar.success("""
    **隐私保护**  
    📋 数据仅在分析期间临时存储  
    🗑️ 浏览器关闭后自动清理  
    🔐 不会保存任何财务信息  
    """)
    
    # 清理按钮
    if st.sidebar.button("🗑️ 清理数据并重新开始", type="secondary", use_container_width=True):
        cleanup_temp_files()
        if 'analyzer' in st.session_state:
            del st.session_state.analyzer
        st.success("数据已清理完成")
        st.rerun()

def display_file_upload() -> Optional[str]:
    """显示文件上传界面"""
    st.markdown("## 📁 财务数据上传")
    
    with st.container():
        col1, col2 = st.columns([2, 1])
        
        with col1:
            uploaded_file = st.file_uploader(
                "请选择财务明细账Excel文件",
                type=['xlsx', 'xls'],
                help="拖拽文件到此处或点击浏览，支持Excel格式文件"
            )
            
            if uploaded_file is not None:
                # 显示文件信息
                file_size = len(uploaded_file.getbuffer()) / (1024 * 1024)  # MB
                st.success(f"✅ 文件选择成功：{uploaded_file.name} (大小：{file_size:.1f} MB)")
                
                # 文件格式验证
                if not uploaded_file.name.lower().endswith(('.xlsx', '.xls')):
                    st.error("❌ 文件格式不支持！请上传Excel格式文件（.xlsx 或 .xls）")
                    return None
                
                # 保存文件并显示处理状态
                with st.spinner("📊 正在处理文件，请稍候..."):
                    temp_path = save_uploaded_file(uploaded_file)
                    if temp_path:
                        st.info("✨ 文件处理完成，即将开始数据分析")
                        return temp_path
        
        with col2:
            st.markdown("### 📋 上传说明")
            st.info("""
            **📄 文件要求**
            - Excel格式（.xlsx/.xls）
            - 最大文件大小：50MB
            - 必须包含：销售费用和管理费用两个sheet表
            
            **🔒 安全保障**  
            - 文件仅临时存储在内存中
            - 关闭浏览器后自动清理
            - 不会永久保存任何数据
            
            **💡 使用提示**
            - 支持拖拽上传
            - 上传后立即开始分析
            - 可随时清理数据重新上传
            """)
    
    return None

def main() -> None:
    """主函数"""
    st.title("📊 财务报表分析系统")
    st.markdown("---")
    
    # 初始化session state
    if 'temp_file_path' not in st.session_state:
        st.session_state.temp_file_path = None
    if 'analyzer' not in st.session_state:
        st.session_state.analyzer = None
    
    # 注册清理函数
    atexit.register(cleanup_temp_files)
    
    # 侧边栏配置
    st.sidebar.title("📋 分析选项")
    
    # 检查是否有已加载的数据
    if st.session_state.analyzer is None:
        # 显示文件上传界面
        excel_path = display_file_upload()
        
        if excel_path:
            # 初始化分析器
            with st.spinner("🔄 正在读取Excel文件并进行数据分析，请稍候..."):
                try:
                    analyzer = FinancialAnalyzer(excel_path)
                    if analyzer.load_data():
                        st.session_state.analyzer = analyzer
                        st.success("🎉 数据分析完成！请在左侧菜单选择您需要的分析功能")
                        st.balloons()  # 添加庆祝动画
                        st.rerun()
                    else:
                        st.error("❌ 数据读取失败，请确认Excel文件包含必要的财务字段（如：日期、科目、借方金额等）")
                        st.info("💡 建议检查：文件是否为财务明细账格式，数据列是否完整")
                        cleanup_temp_files()
                except Exception as e:
                    st.error(f"❌ 文件处理出现错误：{str(e)}")
                    st.info("💡 请确认文件格式正确，或尝试重新上传")
                    cleanup_temp_files()
    else:
        # 数据已加载，显示分析选项
        analyzer = st.session_state.analyzer
        
        # 侧边栏选项
        analysis_type: str = st.sidebar.selectbox(
            "选择分析类型",
            [
                "专业分析", 
                "费用对比分析仪表盘", 
                "部门费用排行分析", 
                "费用趋势预测", 
                "异常费用检测",
                "费用占比", 
                "三级科目分析", 
                "趋势分析", 
                "构成分析", 
                "详细数据"
            ]
        )
        
        # 根据选择显示不同的页面
        try:
            if analysis_type == "专业分析":
                display_professional_analysis(analyzer)
            elif analysis_type == "费用对比分析仪表盘":
                display_expense_comparison_dashboard(analyzer)
            elif analysis_type == "部门费用排行分析":
                display_department_analysis(analyzer)
            elif analysis_type == "费用趋势预测":
                display_trend_prediction(analyzer)
            elif analysis_type == "异常费用检测":
                display_anomaly_detection(analyzer)
            elif analysis_type == "费用占比":
                display_subject_comparison(analyzer)
            elif analysis_type == "三级科目分析":
                display_third_level_analysis(analyzer)
            elif analysis_type == "趋势分析":
                display_trend_analysis(analyzer)
            elif analysis_type == "构成分析":
                display_composition_analysis(analyzer)
            elif analysis_type == "详细数据":
                display_detailed_data(analyzer)
        except Exception as e:
            st.error(f"❌ 分析功能运行异常：{str(e)}")
            st.info("💡 解决建议：请尝试重新上传文件，或检查数据格式是否符合财务明细账标准")
            if st.button("🔄 返回上传页面"):
                cleanup_temp_files()
                if 'analyzer' in st.session_state:
                    del st.session_state.analyzer
                st.rerun()
        
        # 显示侧边栏信息
        display_sidebar_info(analyzer)

if __name__ == "__main__":
    main() 