"""
A/B 测试分析平台 + 招聘 JD 分析平台
主入口文件

运行方式: streamlit run app.py
"""

import streamlit as st
import pandas as pd
import os

# 页面配置
st.set_page_config(
    page_title='数据分析平台',
    page_icon='📊',
    layout='wide',
    initial_sidebar_state='expanded',
)

# 自定义样式
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        padding: 1rem 0;
    }
    .sub-header {
        font-size: 1.1rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 1rem;
        color: white;
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)


def load_sample_data():
    """加载内置样例数据。"""
    data_dir = os.path.join(os.path.dirname(__file__), 'data')

    ab_path = os.path.join(data_dir, 'ab_sample.csv')
    jd_path = os.path.join(data_dir, 'jd_sample.csv')

    ab_df = pd.read_csv(ab_path) if os.path.exists(ab_path) else None
    jd_df = pd.read_csv(jd_path) if os.path.exists(jd_path) else None

    return ab_df, jd_df


def generate_and_save_data():
    """生成样例数据并保存。"""
    from modules.sample_data import save_sample_data
    data_dir = os.path.join(os.path.dirname(__file__), 'data')
    ab_df, jd_df = save_sample_data(data_dir)
    return ab_df, jd_df


def main():
    """主函数。"""

    # ========== 侧边栏导航 ==========
    st.sidebar.markdown('# 📊 数据分析平台')
    st.sidebar.markdown('---')

    page = st.sidebar.radio(
        '选择功能模块',
        ['🏠 项目首页', '🔬 A/B 测试分析', '💼 招聘 JD 分析'],
        index=0,
    )

    st.sidebar.markdown('---')
    st.sidebar.markdown("""
    ### 📖 项目说明
    本平台包含两个核心模块：
    - **A/B 测试分析**：转化率检验、功效分析、样本量估计
    - **招聘 JD 分析**：技能词频、岗位分类、薪资分析

    **技术栈**: Python, Streamlit, pandas, numpy, scipy, statsmodels, plotly, jieba
    """)

    st.sidebar.markdown('---')
    st.sidebar.markdown('**作者**: 统计学大三学生')
    st.sidebar.markdown('**用途**: 课程项目 / 简历展示')

    # ========== 加载数据 ==========
    ab_df, jd_df = load_sample_data()

    # 如果数据不存在，自动生成
    if ab_df is None or jd_df is None:
        with st.spinner('首次运行，正在生成样例数据...'):
            ab_df, jd_df = generate_and_save_data()
        st.success('样例数据已生成！')

    # ========== 页面路由 ==========
    if page == '🏠 项目首页':
        render_home(ab_df, jd_df)
    elif page == '🔬 A/B 测试分析':
        from pages.page_ab_test import render
        render(ab_df)
    elif page == '💼 招聘 JD 分析':
        from pages.page_jd_analysis import render
        render(jd_df)


def render_home(ab_df, jd_df):
    """渲染首页。"""

    st.markdown('<div class="main-header">📊 数据分析平台</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">A/B 测试分析 + 招聘 JD 分析 | 统计学课程项目</div>', unsafe_allow_html=True)

    st.markdown('---')

    # 项目简介
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("""
        ### 🔬 A/B 测试分析平台

        基于电商场景的 A/B 测试全流程分析工具：

        - 📊 **数据概览**：实验组/对照组基本统计量
        - 🧪 **统计检验**：Z 检验（转化率）、T 检验（连续指标）
        - 📐 **置信区间**：转化率差异的置信区间估计
        - 📈 **功效分析**：功效曲线、样本量估计
        - 💼 **业务解释**：将统计结论翻译为业务语言

        **统计方法**: 双样本比例 Z 检验（proportions_ztest）、Welch's t 检验、Mann-Whitney U 检验、功效分析（NormalIndPower）
        """)

    with col2:
        st.markdown("""
        ### 💼 招聘 JD 分析平台

        面向求职者的数据岗位市场分析工具：

        - 🔤 **技能词频**：高频技能词提取与可视化
        - 🎯 **岗位分类**：数据分析师、数据科学家、算法工程师等
        - 🏙️ **城市分布**：各城市岗位数量与占比
        - 💰 **薪资分析**：薪资分布、按岗位/城市对比
        - 🎯 **求职建议**：个性化技能提升与求职策略

        **技术方法**: jieba 分词、词频统计、数据可视化
        """)

    st.markdown('---')

    # 数据概览指标
    st.markdown('### 📋 内置样例数据概览')

    col1, col2, col3, col4 = st.columns(4)
    col1.metric('A/B 测试样本量', f"{len(ab_df):,} 条")
    col2.metric('招聘 JD 数量', f"{len(jd_df):,} 条")
    col3.metric('涉及城市', f"{jd_df['city'].nunique()} 个")
    col4.metric('岗位方向', f"{jd_df['category'].nunique()} 个")

    st.markdown('---')

    # 技术栈
    st.markdown('### 🛠️ 技术栈')

    tech_cols = st.columns(4)
    techs = [
        ('Python', '核心编程语言'),
        ('Streamlit', 'Web 应用框架'),
        ('pandas / numpy', '数据处理与计算'),
        ('scipy', '统计检验（t 检验、Mann-Whitney U）'),
        ('statsmodels', '比例检验与功效分析'),
        ('plotly', '交互式可视化'),
        ('jieba', '中文分词'),
        ('Git', '版本控制'),
    ]

    for i, (tech, desc) in enumerate(techs):
        with tech_cols[i % 4]:
            st.markdown(f"**{tech}**  \n{desc}")

    st.markdown('---')

    # 使用说明
    st.markdown('### 🚀 使用说明')
    st.code('pip install -r requirements.txt\nstreamlit run app.py', language='bash')

    st.markdown("""
    1. 安装依赖包
    2. 运行 Streamlit 应用
    3. 在浏览器中打开，选择功能模块
    4. 可上传自己的数据或使用内置样例数据
    """)


if __name__ == '__main__':
    main()
