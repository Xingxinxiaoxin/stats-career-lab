"""
招聘 JD 分析可视化模块
使用 Plotly 生成交互式图表。
"""

import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np


def plot_skill_bar(skill_df, top_n=20):
    """
    绘制技能词频 Top N 柱状图。
    """
    top_skills = skill_df.head(top_n)

    fig = px.bar(
        top_skills,
        x='count',
        y='skill',
        orientation='h',
        color='count',
        color_continuous_scale='Viridis',
        labels={'skill': '技能', 'count': '出现次数'},
        title=f'技能词频 Top {top_n}',
    )
    fig.update_layout(
        template='plotly_white',
        height=500,
        yaxis=dict(autorange='reversed'),
        coloraxis_showscale=False,
    )
    return fig


def plot_skill_cloud(skill_df, top_n=50):
    """
    绘制技能气泡图（使用 plotly scatter 模拟）。
    """
    top_skills = skill_df.head(top_n).copy()
    top_skills['size'] = (top_skills['count'] / top_skills['count'].max() * 40 + 10).astype(int)

    # 随机排列位置
    np.random.seed(42)
    top_skills['x'] = np.random.uniform(0, 100, len(top_skills))
    top_skills['y'] = np.random.uniform(0, 100, len(top_skills))

    fig = px.scatter(
        top_skills,
        x='x',
        y='y',
        size='size',
        color='count',
        text='skill',
        color_continuous_scale='Turbo',
        size_max=50,
        labels={'count': '出现次数'},
        title='技能气泡图',
    )
    fig.update_traces(textposition='middle center', textfont_size=12)
    fig.update_layout(
        template='plotly_white',
        height=450,
        xaxis=dict(visible=False),
        yaxis=dict(visible=False),
        coloraxis_showscale=False,
    )
    return fig


def plot_city_distribution(city_df):
    """
    绘制城市岗位分布柱状图 + 饼图。
    """
    # 柱状图
    fig_bar = px.bar(
        city_df,
        x='city',
        y='count',
        color='city',
        text='count',
        labels={'city': '城市', 'count': '岗位数量'},
        title='各城市岗位数量分布',
        color_discrete_sequence=px.colors.qualitative.Set2,
    )
    fig_bar.update_layout(template='plotly_white', height=400, showlegend=False)
    fig_bar.update_traces(textposition='outside')

    # 饼图
    fig_pie = px.pie(
        city_df,
        values='count',
        names='city',
        title='城市岗位占比',
        color_discrete_sequence=px.colors.qualitative.Set2,
        hole=0.4,
    )
    fig_pie.update_layout(template='plotly_white', height=400)

    return fig_bar, fig_pie


def plot_salary_distribution(df):
    """
    绘制薪资分布直方图。
    """
    df = df.copy()
    df['salary_avg'] = (df['salary_min'] + df['salary_max']) / 2

    fig = px.histogram(
        df,
        x='salary_avg',
        nbins=25,
        color_discrete_sequence=['#636EFA'],
        labels={'salary_avg': '平均年薪（万元）'},
        title='薪资分布直方图',
    )
    fig.add_vline(x=df['salary_avg'].mean(), line_dash='dash', line_color='red',
                  annotation_text=f"均值: {df['salary_avg'].mean():.1f}万")
    fig.add_vline(x=df['salary_avg'].median(), line_dash='dash', line_color='green',
                  annotation_text=f"中位数: {df['salary_avg'].median():.1f}万")
    fig.update_layout(template='plotly_white', height=400)
    return fig


def plot_salary_by_category(df):
    """
    绘制各岗位方向薪资箱线图。
    """
    df = df.copy()
    df['salary_avg'] = (df['salary_min'] + df['salary_max']) / 2

    fig = px.box(
        df,
        x='category',
        y='salary_avg',
        color='category',
        labels={'category': '岗位方向', 'salary_avg': '平均年薪（万元）'},
        title='各岗位方向薪资分布',
        color_discrete_sequence=px.colors.qualitative.Set2,
    )
    fig.update_layout(template='plotly_white', height=450, showlegend=False)
    return fig


def plot_salary_by_city(df):
    """
    绘制各城市薪资对比柱状图。
    """
    df = df.copy()
    df['salary_avg'] = (df['salary_min'] + df['salary_max']) / 2
    city_salary = df.groupby('city')['salary_avg'].agg(['mean', 'median']).reset_index()
    city_salary = city_salary.sort_values('mean', ascending=False)

    fig = go.Figure()
    fig.add_trace(go.Bar(
        name='平均薪资',
        x=city_salary['city'],
        y=city_salary['mean'],
        marker_color='#636EFA',
        text=city_salary['mean'].round(1),
        textposition='outside',
    ))
    fig.add_trace(go.Bar(
        name='中位数薪资',
        x=city_salary['city'],
        y=city_salary['median'],
        marker_color='#EF553B',
        text=city_salary['median'].round(1),
        textposition='outside',
    ))

    fig.update_layout(
        title='各城市薪资对比',
        xaxis_title='城市',
        yaxis_title='年薪（万元）',
        barmode='group',
        template='plotly_white',
        height=400,
    )
    return fig


def plot_category_distribution(df):
    """
    绘制岗位方向分布。
    """
    cat_counts = df['category'].value_counts().reset_index()
    cat_counts.columns = ['category', 'count']

    fig = px.pie(
        cat_counts,
        values='count',
        names='category',
        title='岗位方向分布',
        color_discrete_sequence=px.colors.qualitative.Set2,
        hole=0.35,
    )
    fig.update_layout(template='plotly_white', height=400)
    return fig


def plot_experience_distribution(df):
    """
    绘制经验要求分布。
    """
    exp_order = ['应届生', '1-3年', '3-5年', '5-10年', '10年以上']
    exp_counts = df['experience'].value_counts().reindex(exp_order).dropna().reset_index()
    exp_counts.columns = ['experience', 'count']

    fig = px.bar(
        exp_counts,
        x='experience',
        y='count',
        text='count',
        color='experience',
        labels={'experience': '经验要求', 'count': '岗位数量'},
        title='经验要求分布',
        color_discrete_sequence=px.colors.qualitative.Pastel,
    )
    fig.update_layout(template='plotly_white', height=400, showlegend=False)
    fig.update_traces(textposition='outside')
    return fig


def plot_education_distribution(df):
    """
    绘制学历要求分布。
    """
    edu_counts = df['education'].value_counts().reset_index()
    edu_counts.columns = ['education', 'count']

    fig = px.pie(
        edu_counts,
        values='count',
        names='education',
        title='学历要求分布',
        color_discrete_sequence=px.colors.qualitative.Pastel,
    )
    fig.update_layout(template='plotly_white', height=400)
    return fig


def plot_skill_radar(skill_dfs, categories):
    """
    绘制各岗位方向的技能雷达图。
    """
    # 取各方向 top 5 技能的并集
    all_top_skills = set()
    for df in skill_dfs:
        all_top_skills.update(df.head(5)['skill'].tolist())
    all_top_skills = sorted(all_top_skills)[:10]  # 最多取 10 个

    fig = go.Figure()
    colors = ['#636EFA', '#EF553B', '#00CC96', '#AB63FA', '#FFA15A']

    for i, (cat, skill_df) in enumerate(zip(categories, skill_dfs)):
        skill_dict = dict(zip(skill_df['skill'], skill_df['count']))
        values = [skill_dict.get(s, 0) for s in all_top_skills]
        values.append(values[0])  # 闭合
        cats = all_top_skills + [all_top_skills[0]]

        fig.add_trace(go.Scatterpolar(
            r=values,
            theta=cats,
            fill='toself',
            name=cat,
            line_color=colors[i % len(colors)],
            opacity=0.6,
        ))

    fig.update_layout(
        title='各岗位方向技能需求雷达图',
        polar=dict(radialaxis=dict(visible=True)),
        template='plotly_white',
        height=500,
    )
    return fig
