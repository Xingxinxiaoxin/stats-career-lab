"""
A/B 测试分析页面
"""

import streamlit as st
import pandas as pd
import numpy as np
from modules.ab_test import (
    get_group_stats, z_test_proportions, t_test_continuous,
    mannwhitney_revenue, confidence_interval_proportion,
    sample_size_estimation, power_curve, business_interpretation,
)
from modules.ab_visuals import (
    plot_conversion_bar, plot_ci_within_group, plot_ci_diff,
    plot_continuous_distribution, plot_power_curve,
    plot_sample_size_vs_mde, plot_revenue_distribution,
)


def _validate_ab_data(df):
    """校验上传的 A/B 数据是否合法，返回 (df, error_msg)。"""
    required = ['group', 'converted']
    missing = [c for c in required if c not in df.columns]
    if missing:
        return None, f"缺少必需字段: {missing}。需要至少包含 group 和 converted 列。"

    df = df.copy()

    # group 大小写归一化
    df['group'] = df['group'].astype(str).str.strip().str.lower()

    groups = set(df['group'].dropna().unique())
    if not {'control', 'treatment'}.issubset(groups):
        return None, f"group 列必须包含 'control' 和 'treatment'，当前值: {groups}"

    # converted 字符串 "0"/"1" 转整数
    df['converted'] = pd.to_numeric(df['converted'], errors='coerce')
    if df['converted'].isna().any():
        return None, "converted 列包含无法解析为 0/1 的值，请检查数据。"
    df['converted'] = df['converted'].astype(int)
    unique_vals = set(df['converted'].unique())
    if not unique_vals.issubset({0, 1}):
        return None, f"converted 列应为 0/1，当前值: {unique_vals}"

    # 补全可选列
    if 'user_id' not in df.columns:
        df = df.copy()
        df['user_id'] = range(1, len(df) + 1)
    for col in ['session_time', 'page_views', 'revenue']:
        if col not in df.columns:
            df = df.copy()
            df[col] = 0

    return df, None


def render(df=None):
    """渲染 A/B 测试分析页面。"""

    st.markdown('## 📊 A/B 测试分析平台')
    st.markdown('---')

    # ========== CSV 上传 ==========
    uploaded = st.file_uploader('上传 A/B 测试 CSV 数据', type=['csv'],
                                help='必需字段: group, converted。可选: user_id, session_time, page_views, revenue')
    if uploaded is not None:
        try:
            raw = pd.read_csv(uploaded)
            df, err = _validate_ab_data(raw)
            if err:
                st.error(f"数据校验失败: {err}")
                return
            st.success(f"已加载上传数据: {len(df)} 条记录")
        except Exception as e:
            st.error(f"读取 CSV 失败: {e}")
            return

    if df is None:
        st.info('请上传 CSV 数据或使用内置样例数据。')
        return

    # ========== 侧边栏参数 ==========
    st.sidebar.markdown('### ⚙️ 分析参数')
    confidence_level = st.sidebar.slider('置信水平', 0.90, 0.99, 0.95, 0.01)
    alpha = 1 - confidence_level

    # ========== 数据概览 ==========
    st.markdown('### 📋 数据概览')
    col1, col2, col3, col4 = st.columns(4)

    stats_dict = get_group_stats(df)
    col1.metric('对照组样本量', f"{stats_dict['control']['n']:,}")
    col2.metric('实验组样本量', f"{stats_dict['treatment']['n']:,}")
    col3.metric('对照组转化率', f"{stats_dict['control']['mean']:.2%}")
    col4.metric('实验组转化率', f"{stats_dict['treatment']['mean']:.2%}")

    st.markdown(f"""
    - **Uplift（相对提升）**: {stats_dict['uplift']:.2%}
    - **绝对差异**: {stats_dict['absolute_diff']:.4f}
    """)

    with st.expander('📄 查看原始数据（前 100 行）'):
        st.dataframe(df.head(100), use_container_width=True)

    st.markdown('---')

    # ========== 转化率分析 ==========
    st.markdown('### 🔬 转化率分析')

    tab1, tab2, tab3 = st.tabs(['转化率对比', '置信区间', '收入分布'])

    with tab1:
        fig = plot_conversion_bar(stats_dict, confidence=confidence_level)
        st.plotly_chart(fig, use_container_width=True)

    with tab2:
        ci_result = confidence_interval_proportion(df, confidence=confidence_level)

        # 显示边界警告
        if ci_result.get('warnings'):
            for w in ci_result['warnings']:
                st.warning(w)

        # 组内 CI
        fig1 = plot_ci_within_group(ci_result, confidence=confidence_level)
        st.plotly_chart(fig1, use_container_width=True)

        st.markdown(f"""
        | 指标 | 对照组 | 实验组 |
        |------|--------|--------|
        | 转化率 | {ci_result['control']['proportion']:.4f} | {ci_result['treatment']['proportion']:.4f} |
        | 标准误 | {ci_result['control']['se']:.6f} | {ci_result['treatment']['se']:.6f} |
        | CI 下界 | {ci_result['control']['ci_lower']:.4f} | {ci_result['treatment']['ci_lower']:.4f} |
        | CI 上界 | {ci_result['control']['ci_upper']:.4f} | {ci_result['treatment']['ci_upper']:.4f} |
        """)

        # 差异 CI
        fig2 = plot_ci_diff(ci_result, confidence=confidence_level)
        st.plotly_chart(fig2, use_container_width=True)

    with tab3:
        fig = plot_revenue_distribution(df)
        st.plotly_chart(fig, use_container_width=True)

    st.markdown('---')

    # ========== 统计检验 ==========
    st.markdown('### 🧪 统计检验')

    tab_z, tab_t = st.tabs(['Z 检验（转化率）', 'T 检验 / Mann-Whitney U（连续指标）'])

    with tab_z:
        try:
            z_result = z_test_proportions(df, alpha=alpha)
            st.markdown(f"""
            #### 双样本比例 Z 检验（proportions_ztest）

            | 指标 | 值 |
            |------|-----|
            | Z 统计量 | {z_result['z_stat']:.4f} |
            | P 值 | {z_result['p_value']:.6f} |
            | 显著性水平 α | {z_result['alpha']} |
            | 结论 | {'✅ 拒绝零假设（显著）' if z_result['significant'] else '❌ 无法拒绝零假设（不显著）'} |
            """)
        except ValueError as e:
            st.error(f"Z 检验失败: {e}")

    with tab_t:
        metric = st.selectbox('选择连续指标', ['session_time', 'page_views', 'revenue'],
                              format_func={'session_time': '停留时间', 'page_views': '浏览页面数', 'revenue': '消费金额'}.get)
        metric_labels = {'session_time': '停留时间（秒）', 'page_views': '浏览页面数', 'revenue': '消费金额（元）'}

        try:
            # T 检验
            t_result = t_test_continuous(df, metric_col=metric, alpha=alpha)

            # 通用连续指标分布图
            fig = plot_continuous_distribution(df, metric_col=metric, metric_label=metric_labels.get(metric, metric))
            st.plotly_chart(fig, use_container_width=True)

            st.markdown(f"""
            #### 独立样本 T 检验（Welch's t-test）

            | 指标 | 值 |
            |------|-----|
            | T 统计量 | {t_result['t_stat']:.4f} |
            | P 值 | {t_result['p_value']:.6f} |
            | 显著性水平 α | {t_result['alpha']} |
            | 结论 | {'✅ 拒绝零假设（显著）' if t_result['significant'] else '❌ 无法拒绝零假设（不显著）'} |
            """)

            # 收入指标补充 Mann-Whitney U
            if metric == 'revenue':
                st.markdown('---')
                st.markdown('#### 补充：Mann-Whitney U 检验')
                st.caption('收入数据通常偏态分布（大量为 0），Mann-Whitney U 不要求正态性假设，结果更稳健。')

                mw_result = mannwhitney_revenue(df)
                st.markdown(f"""
                | 指标 | 值 |
                |------|-----|
                | U 统计量 | {mw_result['u_stat']:.0f} |
                | P 值 | {mw_result['p_value']:.6f} |
                | **ARPU（对照组）** | {mw_result['arpu_control']:.2f} 元 |
                | **ARPU（实验组）** | {mw_result['arpu_treatment']:.2f} 元 |
                | **AOV（对照组，仅转化）** | {mw_result['aov_control']:.2f} 元 |
                | **AOV（实验组，仅转化）** | {mw_result['aov_treatment']:.2f} 元 |
                """)

                st.info("""
                - **ARPU (Average Revenue Per User)**：所有用户的平均收入，包含大量零值
                - **AOV (Average Order Value)**：仅已转化用户的平均订单金额
                - 收入数据右偏严重，建议结合 Mann-Whitney U 检验结果判断显著性
                """)

        except ValueError as e:
            st.error(f"检验失败: {e}")

    st.markdown('---')

    # ========== 业务解释 ==========
    st.markdown('### 💼 业务解释')

    try:
        ci_result = confidence_interval_proportion(df, confidence=confidence_level)
        z_result = z_test_proportions(df, alpha=alpha)
        interp = business_interpretation(stats_dict, z_result, ci_result, confidence=confidence_level)

        st.success(f"**结论**: {interp['conclusion']}")
        st.markdown(f"**详细说明**: {interp['detail']}")
        st.info(f"**置信区间解读**: {interp['ci_interpretation']}")
        st.warning(f"**建议**: {interp['recommendation']}")
    except ValueError as e:
        st.error(f"业务解释生成失败: {e}")

    st.markdown('---')

    # ========== 功效分析 ==========
    st.markdown('### 📈 功效分析与样本量估计')

    tab_power, tab_sample = st.tabs(['功效曲线', '样本量估计'])

    with tab_power:
        baseline_rate = stats_dict['control']['mean']
        mde = st.slider('最小可检测效应 MDE（相对提升 %）', 5, 50, 10, 5) / 100

        try:
            power_df = power_curve(baseline_rate, mde, alpha=alpha)
            current_n = stats_dict['control']['n']
            fig = plot_power_curve(power_df, current_n=current_n)
            st.plotly_chart(fig, use_container_width=True)

            # 当前功效
            from statsmodels.stats.power import NormalIndPower
            effect_size = 2 * (np.arcsin(np.sqrt(baseline_rate * (1 + mde))) - np.arcsin(np.sqrt(baseline_rate)))
            analysis = NormalIndPower()
            current_power = analysis.solve_power(effect_size=effect_size, nobs1=current_n, alpha=alpha, alternative='two-sided')
            st.markdown(f"当前每组样本量 **{current_n:,}**，基线转化率 **{baseline_rate:.2%}**，MDE **{mde:.0%}**，当前功效 **{current_power:.2%}**")
        except ValueError as e:
            st.error(f"功效分析失败: {e}")

    with tab_sample:
        st.markdown('#### 样本量计算器')
        col1, col2, col3 = st.columns(3)
        calc_baseline = col1.number_input('基线转化率', 0.01, 0.99, 0.12, 0.01)
        calc_mde = col2.number_input('MDE（相对提升）', 0.01, 0.99, 0.10, 0.01)
        calc_power = col3.number_input('统计功效 (1-β)', 0.70, 0.99, 0.80, 0.01)

        try:
            n_needed = sample_size_estimation(calc_baseline, calc_mde, alpha=alpha, power=calc_power)
            st.metric('每组所需样本量', f"{n_needed:,}")
            st.metric('两组合计', f"{n_needed * 2:,}")

            fig = plot_sample_size_vs_mde(calc_baseline, alpha=alpha, power=calc_power)
            st.plotly_chart(fig, use_container_width=True)
        except ValueError as e:
            st.error(f"样本量估计失败: {e}")
