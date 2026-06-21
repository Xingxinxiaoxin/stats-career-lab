"""
招聘 JD 分析页面
"""

import streamlit as st
import pandas as pd
from modules.jd_analysis import (
    extract_skills, classify_job_direction, city_distribution,
    salary_analysis, generate_career_advice, skill_demand_by_category,
    experience_analysis, education_analysis, extract_skills_from_text,
    _split_skills,
)
from modules.jd_visuals import (
    plot_skill_bar, plot_skill_cloud, plot_city_distribution,
    plot_salary_distribution, plot_salary_by_category, plot_salary_by_city,
    plot_category_distribution, plot_experience_distribution,
    plot_education_distribution, plot_skill_radar,
)


def _validate_jd_data(df):
    """校验并补全上传的 JD 数据，返回 (df, error_msg)。"""
    required = ['title', 'company', 'city', 'salary_min', 'salary_max']
    missing = [c for c in required if c not in df.columns]
    if missing:
        return None, f"缺少必需字段: {missing}。需要至少包含: title, company, city, salary_min, salary_max"

    df = df.copy()

    # 薪资列转数值并校验
    df['salary_min'] = pd.to_numeric(df['salary_min'], errors='coerce')
    df['salary_max'] = pd.to_numeric(df['salary_max'], errors='coerce')
    if df['salary_min'].isna().any() or df['salary_max'].isna().any():
        bad_rows = df[df['salary_min'].isna() | df['salary_max'].isna()].index.tolist()
        return None, f"salary_min / salary_max 包含无法解析为数字的值（行 {bad_rows[:5]}...），请检查数据。"
    if (df['salary_min'] > df['salary_max']).any():
        bad_rows = df[df['salary_min'] > df['salary_max']].index.tolist()
        return None, f"salary_min > salary_max（行 {bad_rows[:5]}...），请检查数据。"

    # 补全 category
    if 'category' not in df.columns:
        df['category'] = df['title'].apply(classify_job_direction)

    # 补全 skills：如果没有 skills 但有 jd_text，从 jd_text 中提取
    if 'skills' not in df.columns:
        if 'jd_text' in df.columns:
            # 从 jd_text 中用技能词典匹配
            all_known = set()
            for skills_list in __import__('modules.jd_analysis', fromlist=['SKILL_KEYWORDS']).SKILL_KEYWORDS.values():
                all_known.update(skills_list)

            def extract_skills_str(text):
                if pd.isna(text):
                    return ''
                text_lower = str(text).lower()
                matched = [s for s in all_known if s.lower() in text_lower]
                return '、'.join(matched) if matched else ''

            df['skills'] = df['jd_text'].apply(extract_skills_str)
        else:
            df['skills'] = ''

    # 补全可选列
    for col, default in [('experience', '未知'), ('education', '未知'), ('jd_text', '')]:
        if col not in df.columns:
            df[col] = default

    return df, None


def render(df=None):
    """渲染招聘 JD 分析页面。"""

    st.markdown('## 💼 招聘 JD 分析平台')
    st.markdown('---')

    # ========== CSV 上传 ==========
    uploaded = st.file_uploader('上传招聘 JD CSV 数据', type=['csv'],
                                help='必需字段: title, company, city, salary_min, salary_max。可选: category, skills, experience, education, jd_text')
    if uploaded is not None:
        try:
            raw = pd.read_csv(uploaded)
            df, err = _validate_jd_data(raw)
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

    # ========== 数据概览 ==========
    st.markdown('### 📋 数据概览')
    col1, col2, col3, col4 = st.columns(4)
    col1.metric('岗位总数', f"{len(df):,}")
    col2.metric('涉及城市', f"{df['city'].nunique()} 个")
    col3.metric('岗位方向', f"{df['category'].nunique()} 个")
    col4.metric('平均薪资', f"{((df['salary_min'] + df['salary_max']) / 2).mean():.1f} 万/年")

    with st.expander('📄 查看原始数据（前 100 行）'):
        st.dataframe(df.head(100), use_container_width=True)

    st.markdown('---')

    # ========== 技能词频分析 ==========
    st.markdown('### 🔤 技能词频分析')

    tab_bar, tab_cloud, tab_text = st.tabs(['词频柱状图', '技能气泡图', 'JD 原文关键词'])

    with tab_bar:
        skill_df = extract_skills(df['skills'])
        fig = plot_skill_bar(skill_df, top_n=20)
        st.plotly_chart(fig, use_container_width=True)

        with st.expander('📊 完整技能词频表'):
            st.dataframe(skill_df, use_container_width=True, height=300)

    with tab_cloud:
        fig = plot_skill_cloud(skill_df, top_n=40)
        st.plotly_chart(fig, use_container_width=True)

    with tab_text:
        st.markdown('#### JD 原文关键词分析')
        st.caption('从 title + skills + jd_text 中提取关键词（技能词典匹配 + jieba 分词）')

        # 拼接文本列
        text_parts = [df['title'].fillna('')]
        if 'skills' in df.columns:
            text_parts.append(df['skills'].fillna(''))
        if 'jd_text' in df.columns:
            text_parts.append(df['jd_text'].fillna(''))
        combined_text = text_parts[0]
        for part in text_parts[1:]:
            combined_text = combined_text + ' ' + part

        keyword_df = extract_skills_from_text(combined_text, top_n=50)

        if len(keyword_df) > 0:
            # extract_skills_from_text 返回 keyword/count，plot_skill_bar 需要 skill/count
            keyword_df = keyword_df.rename(columns={'keyword': 'skill'})
            fig = plot_skill_bar(keyword_df, top_n=20)
            st.plotly_chart(fig, use_container_width=True)

            with st.expander('📊 完整关键词表'):
                st.dataframe(keyword_df, use_container_width=True, height=300)
        else:
            st.info('未提取到关键词，请检查数据中是否包含 skills 或 jd_text 列。')

    st.markdown('---')

    # ========== 岗位方向分析 ==========
    st.markdown('### 🎯 岗位方向分析')

    tab_cat, tab_radar = st.tabs(['岗位分布', '技能雷达图'])

    with tab_cat:
        fig = plot_category_distribution(df)
        st.plotly_chart(fig, use_container_width=True)

        # 各方向详情
        cat_skill_map = skill_demand_by_category(df)
        for cat, cat_skills in cat_skill_map.items():
            with st.expander(f'📌 {cat} - 热门技能'):
                st.dataframe(cat_skills, use_container_width=True, hide_index=True)

    with tab_radar:
        categories = df['category'].unique().tolist()
        selected_cats = st.multiselect('选择对比方向', categories, default=categories[:3])
        if selected_cats:
            skill_dfs = [skill_demand_by_category(df)[cat] for cat in selected_cats]
            fig = plot_skill_radar(skill_dfs, selected_cats)
            st.plotly_chart(fig, use_container_width=True)

    st.markdown('---')

    # ========== 城市分布 ==========
    st.markdown('### 🏙️ 城市分布分析')

    city_df = city_distribution(df)
    fig_bar, fig_pie = plot_city_distribution(city_df)
    col1, col2 = st.columns(2)
    with col1:
        st.plotly_chart(fig_bar, use_container_width=True)
    with col2:
        st.plotly_chart(fig_pie, use_container_width=True)

    st.markdown('---')

    # ========== 薪资分析 ==========
    st.markdown('### 💰 薪资分析')

    salary_info = salary_analysis(df)

    tab_dist, tab_cat_sal, tab_city_sal = st.tabs(['薪资分布', '按岗位方向', '按城市'])

    with tab_dist:
        fig = plot_salary_distribution(df)
        st.plotly_chart(fig, use_container_width=True)

        col1, col2, col3 = st.columns(3)
        col1.metric('平均年薪', f"{salary_info['overall']['mean']:.1f} 万")
        col2.metric('中位数年薪', f"{salary_info['overall']['median']:.1f} 万")
        col3.metric('薪资标准差', f"{salary_info['overall']['std']:.1f} 万")

    with tab_cat_sal:
        fig = plot_salary_by_category(df)
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(salary_info['by_category'], use_container_width=True, hide_index=True)

    with tab_city_sal:
        fig = plot_salary_by_city(df)
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(salary_info['by_city'], use_container_width=True, hide_index=True)

    st.markdown('---')

    # ========== 经验与学历 ==========
    st.markdown('### 📚 经验与学历分析')

    tab_exp, tab_edu = st.tabs(['经验要求', '学历要求'])

    with tab_exp:
        exp_counts, exp_salary = experience_analysis(df)
        fig = plot_experience_distribution(df)
        st.plotly_chart(fig, use_container_width=True)

        st.markdown('#### 经验与薪资关系')
        st.dataframe(exp_salary, use_container_width=True, hide_index=True)

    with tab_edu:
        edu_counts, edu_salary = education_analysis(df)
        fig = plot_education_distribution(df)
        st.plotly_chart(fig, use_container_width=True)

        st.markdown('#### 学历与薪资关系')
        st.dataframe(edu_salary, use_container_width=True, hide_index=True)

    st.markdown('---')

    # ========== 求职建议 ==========
    st.markdown('### 🎯 个性化求职建议')

    col1, col2 = st.columns(2)
    with col1:
        target_category = st.selectbox('目标岗位方向', ['全部'] + df['category'].unique().tolist())
    with col2:
        target_city = st.selectbox('目标城市', ['全部'] + sorted(df['city'].unique().tolist()))

    advice_list = generate_career_advice(
        df,
        target_category=target_category if target_category != '全部' else None,
        target_city=target_city if target_city != '全部' else None,
    )

    for advice in advice_list:
        with st.container():
            st.markdown(f"#### {advice['title']}")
            st.markdown(f"**{advice['content']}**")
            st.markdown(advice['detail'])
            st.markdown('')
