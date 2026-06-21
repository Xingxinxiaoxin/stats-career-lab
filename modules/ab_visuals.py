"""
A/B 测试可视化模块
使用 Plotly 生成交互式图表。
"""

import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
from scipy import stats as sp_stats


def plot_conversion_bar(stats_dict, confidence=0.95):
    """
    绘制对照组 vs 实验组转化率对比柱状图。
    """
    ci_pct = f"{confidence:.0%}"
    z = 1.96 if confidence == 0.95 else sp_stats.norm.ppf(1 - (1 - confidence) / 2)

    fig = go.Figure()

    fig.add_trace(go.Bar(
        name='对照组 (Control)',
        x=['转化率'],
        y=[stats_dict['control']['mean']],
        error_y=dict(
            type='data',
            array=[stats_dict['control']['std'] / np.sqrt(stats_dict['control']['n']) * z],
            visible=True
        ),
        marker_color='#636EFA',
        text=[f"{stats_dict['control']['mean']:.2%}"],
        textposition='outside',
    ))

    fig.add_trace(go.Bar(
        name='实验组 (Treatment)',
        x=['转化率'],
        y=[stats_dict['treatment']['mean']],
        error_y=dict(
            type='data',
            array=[stats_dict['treatment']['std'] / np.sqrt(stats_dict['treatment']['n']) * z],
            visible=True
        ),
        marker_color='#EF553B',
        text=[f"{stats_dict['treatment']['mean']:.2%}"],
        textposition='outside',
    ))

    fig.update_layout(
        title=f'转化率对比（含 {ci_pct} 置信区间误差棒）',
        yaxis_title='转化率',
        barmode='group',
        template='plotly_white',
        height=400,
        yaxis=dict(tickformat='.1%'),
    )

    return fig


def plot_ci_within_group(ci_result, confidence=0.95):
    """
    绘制各组转化率的置信区间（组内 CI）。
    """
    ci_pct = f"{confidence:.0%}"
    fig = go.Figure()

    groups = ['control', 'treatment']
    colors = ['#636EFA', '#EF553B']
    labels = ['对照组', '实验组']

    for i, group in enumerate(groups):
        ci = ci_result[group]
        fig.add_trace(go.Scatter(
            x=[ci['ci_lower'], ci['ci_upper']],
            y=[labels[i], labels[i]],
            mode='lines',
            line=dict(color=colors[i], width=8),
            name=f"{labels[i]} CI",
            showlegend=False,
        ))
        fig.add_trace(go.Scatter(
            x=[ci['proportion']],
            y=[labels[i]],
            mode='markers',
            marker=dict(color=colors[i], size=14, symbol='diamond'),
            name=f"{labels[i]}: {ci['proportion']:.2%}",
        ))

    fig.update_layout(
        title=f'各组转化率 {ci_pct} 置信区间',
        xaxis_title='转化率',
        template='plotly_white',
        height=300,
        xaxis=dict(tickformat='.3f'),
    )
    return fig


def plot_ci_diff(ci_result, confidence=0.95):
    """
    绘制转化率差异的置信区间。
    """
    ci_pct = f"{confidence:.0%}"
    diff = ci_result['diff']
    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=[diff['ci_lower'], diff['ci_upper']],
        y=['转化率差异', '转化率差异'],
        mode='lines',
        line=dict(color='#00CC96', width=8),
        showlegend=False,
    ))
    fig.add_trace(go.Scatter(
        x=[diff['estimate']],
        y=['转化率差异'],
        mode='markers',
        marker=dict(color='#00CC96', size=14, symbol='diamond'),
        name=f"差异: {diff['estimate']:.4f}",
    ))

    fig.add_vline(x=0, line_dash='dash', line_color='gray', opacity=0.5,
                  annotation_text='零假设 (无差异)')

    fig.update_layout(
        title=f'转化率差异 {ci_pct} 置信区间 (Treatment - Control)',
        xaxis_title='转化率差异',
        template='plotly_white',
        height=250,
        xaxis=dict(tickformat='.3f'),
    )
    return fig


def plot_continuous_distribution(df, metric_col='session_time', metric_label='停留时间（秒）'):
    """
    绘制各组连续指标分布（小提琴图 + 箱线图）。
    """
    fig = px.violin(
        df,
        x='group',
        y=metric_col,
        color='group',
        box=True,
        points=False,
        color_discrete_map={'control': '#636EFA', 'treatment': '#EF553B'},
        labels={'group': '实验组别', metric_col: metric_label},
        title=f'{metric_label} 分布对比',
    )
    fig.update_layout(template='plotly_white', height=400)
    return fig


def plot_power_curve(power_df, current_n=None):
    """
    绘制功效曲线（样本量 vs 统计功效）。
    """
    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=power_df['sample_size'],
        y=power_df['power'],
        mode='lines',
        line=dict(color='#636EFA', width=3),
        name='功效曲线',
    ))

    # 80% 功效参考线
    fig.add_hline(y=0.8, line_dash='dash', line_color='red', opacity=0.7,
                  annotation_text='80% 功效基准线')

    # 当前样本量标记
    if current_n is not None:
        fig.add_vline(x=current_n, line_dash='dot', line_color='green', opacity=0.7,
                      annotation_text=f'当前样本量: {current_n}')

    fig.update_layout(
        title='统计功效 vs 样本量',
        xaxis_title='每组样本量',
        yaxis_title='统计功效 (1 - β)',
        template='plotly_white',
        height=400,
        yaxis=dict(range=[0, 1.05]),
    )

    return fig


def plot_sample_size_vs_mde(baseline_rate, alpha=0.05, power=0.8):
    """
    绘制最小可检测效应 vs 所需样本量。
    """
    from modules.ab_test import sample_size_estimation

    mdes = np.arange(0.05, 0.51, 0.01)
    sample_sizes = [sample_size_estimation(baseline_rate, mde, alpha, power) for mde in mdes]

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=mdes * 100,
        y=sample_sizes,
        mode='lines+markers',
        line=dict(color='#AB63FA', width=2),
        marker=dict(size=4),
    ))

    fig.update_layout(
        title=f'最小可检测效应 vs 每组样本量（基线转化率={baseline_rate:.1%}）',
        xaxis_title='最小可检测效应 MDE（%相对提升）',
        yaxis_title='每组所需样本量',
        template='plotly_white',
        height=400,
    )

    return fig


def plot_revenue_distribution(df):
    """
    绘制各组收入分布（仅已转化用户）。
    """
    converted = df[df['converted'] == 1].copy()
    converted['group'] = converted['group'].map({'control': '对照组', 'treatment': '实验组'})

    fig = px.histogram(
        converted,
        x='revenue',
        color='group',
        barmode='overlay',
        opacity=0.7,
        nbins=40,
        color_discrete_map={'对照组': '#636EFA', '实验组': '#EF553B'},
        labels={'revenue': '订单金额（元）', 'group': '组别'},
        title='已转化用户订单金额分布',
    )
    fig.update_layout(template='plotly_white', height=400)
    return fig
