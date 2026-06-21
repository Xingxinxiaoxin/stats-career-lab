"""
招聘 JD 分析核心模块
提供技能词频分析、岗位分类、城市分布、薪资分析、求职建议等功能。
"""

import jieba
import numpy as np
import pandas as pd
from collections import Counter


# 技能关键词词典（用于精准匹配）
SKILL_KEYWORDS = {
    '编程语言': ['Python', 'R', 'Java', 'Go', 'C++', 'SQL', 'Scala', 'Julia', 'JavaScript'],
    '数据工具': ['Excel', 'Tableau', 'PowerBI', 'SPSS', 'SAS', 'Stata', 'Matlab'],
    '大数据': ['Hive', 'Spark', 'Hadoop', 'Flink', 'Kafka', 'ClickHouse', 'Elasticsearch'],
    '机器学习': ['机器学习', '深度学习', 'XGBoost', 'LightGBM', '随机森林', 'SVM', '逻辑回归',
                '特征工程', '模型调优'],
    '深度学习框架': ['TensorFlow', 'PyTorch', 'Keras', 'PaddlePaddle'],
    'NLP/CV': ['NLP', 'CV', 'Transformer', 'BERT', 'GPT', '大模型', 'LLM', '计算机视觉',
               '自然语言处理', '推荐系统'],
    '统计分析': ['统计分析', 'A/B测试', '因果推断', '假设检验', '回归分析', '时间序列',
                '贝叶斯', '实验设计'],
    '数据仓库': ['数据仓库', 'ETL', '数据治理', '指标体系', '用户画像', '数据建模', '数仓'],
    '工程化': ['Docker', 'Kubernetes', 'Linux', 'Git', 'RESTful', 'gRPC', '微服务', '分布式'],
    '产品/业务': ['需求分析', '用户研究', '竞品分析', 'PRD', '敏捷开发', '商业思维', '用户增长',
                 '项目管理', '数据可视化'],
}


def _split_skills(text):
    """统一分隔符：顿号、逗号、分号、空格均支持。"""
    import re
    return [s.strip() for s in re.split(r'[、,，;；\s]+', str(text)) if s.strip()]


def extract_skills(skills_series):
    """
    从技能列提取并统计词频。

    Args:
        skills_series: 技能列（以 '、' 分隔，也支持逗号/空格）

    Returns:
        pd.DataFrame: skill, count 两列
    """
    all_skills = []
    for skills_str in skills_series.dropna():
        all_skills.extend(_split_skills(skills_str))

    counter = Counter(all_skills)
    df = pd.DataFrame(counter.most_common(), columns=['skill', 'count'])
    return df


def extract_keywords_from_text(text_series, top_n=50, stopwords=None):
    """
    使用 jieba 从文本中提取关键词词频。
    """
    if stopwords is None:
        stopwords = {'的', '和', '是', '在', '了', '有', '不', '这', '我', '你', '他', '她',
                     '它', '们', '那', '被', '从', '到', '与', '及', '或', '等', '能', '对',
                     '将', '要', '会', '可以', '上', '下', '中', '为', '以', '也', '都', '就'}

    all_words = []
    for text in text_series.dropna():
        words = jieba.lcut(str(text))
        words = [w.strip() for w in words if len(w.strip()) >= 2 and w.strip() not in stopwords]
        all_words.extend(words)

    counter = Counter(all_words)
    return pd.DataFrame(counter.most_common(top_n), columns=['keyword', 'count'])


def classify_job_direction(title):
    """
    基于标题关键词对岗位进行分类。
    """
    title = str(title).lower()
    if any(k in title for k in ['数据分析师', 'bi', '分析', '经营分析', '策略分析', '业务分析']):
        return '数据分析师'
    elif any(k in title for k in ['数据科学家', '数据挖掘', '量化']):
        return '数据科学家'
    elif any(k in title for k in ['算法', '机器学习', 'nlp', 'cv', '推荐', '深度学习']):
        return '算法工程师'
    elif any(k in title for k in ['后端', 'java', 'go开发', 'python开发', '服务端']):
        return '后端开发'
    elif any(k in title for k in ['产品', 'pm']):
        return '产品经理'
    else:
        return '其他'


def city_distribution(df):
    """
    统计各城市的岗位数量和占比。
    """
    city_counts = df['city'].value_counts().reset_index()
    city_counts.columns = ['city', 'count']
    city_counts['percentage'] = (city_counts['count'] / city_counts['count'].sum() * 100).round(1)
    return city_counts


def salary_analysis(df):
    """
    薪资分析：整体分布、按岗位、按城市。
    """
    df = df.copy()
    df['salary_avg'] = (df['salary_min'] + df['salary_max']) / 2

    result = {
        'overall': {
            'mean': df['salary_avg'].mean(),
            'median': df['salary_avg'].median(),
            'min': df['salary_min'].min(),
            'max': df['salary_max'].max(),
            'std': df['salary_avg'].std(),
        },
        'by_category': df.groupby('category')['salary_avg'].agg(['mean', 'median', 'min', 'max']).round(1).reset_index(),
        'by_city': df.groupby('city')['salary_avg'].agg(['mean', 'median', 'min', 'max']).round(1).reset_index(),
        'by_experience': df.groupby('experience')['salary_avg'].agg(['mean', 'median']).round(1).reset_index(),
    }

    return result


def skill_demand_by_category(df):
    """
    各岗位方向的技能需求分析。
    """
    result = {}
    for category in df['category'].unique():
        cat_df = df[df['category'] == category]
        skill_counts = extract_skills(cat_df['skills'])
        result[category] = skill_counts.head(10)
    return result


def extract_skills_from_text(text_series, top_n=50, stopwords=None):
    """
    从 JD 原文（title + skills + jd_text）中提取关键词，
    先用技能词典匹配，再用 jieba 补充。
    """
    # 扁平化所有技能词典用于匹配
    all_known_skills = set()
    for skills in SKILL_KEYWORDS.values():
        all_known_skills.update(s.lower() for s in skills)

    matched_skills = []
    jieba_words = []

    if stopwords is None:
        stopwords = {'的', '和', '是', '在', '了', '有', '不', '这', '我', '你', '他', '她',
                     '它', '们', '那', '被', '从', '到', '与', '及', '或', '等', '能', '对',
                     '将', '要', '会', '可以', '上', '下', '中', '为', '以', '也', '都', '就',
                     '工作', '负责', '相关', '优先', '熟悉', '了解', '使用', '开发', '经验'}

    for text in text_series.dropna():
        text_str = str(text)
        # 技能词典匹配（大小写不敏感）
        for skill in all_known_skills:
            if skill in text_str.lower():
                # 保留原始大小写
                for orig_skills in SKILL_KEYWORDS.values():
                    for orig in orig_skills:
                        if orig.lower() == skill:
                            matched_skills.append(orig)
                            break
        # jieba 补充
        words = jieba.lcut(text_str)
        words = [w.strip() for w in words if len(w.strip()) >= 2 and w.strip() not in stopwords]
        jieba_words.extend(words)

    # 合并：技能词典优先，jieba 补充
    skill_counter = Counter(matched_skills)
    jieba_counter = Counter(jieba_words)

    # 去掉已在技能词典中出现的 jieba 词
    known_lower = {s.lower() for s in skill_counter.keys()}
    for word in list(jieba_counter.keys()):
        if word.lower() in known_lower:
            del jieba_counter[word]

    combined = skill_counter + jieba_counter
    return pd.DataFrame(combined.most_common(top_n), columns=['keyword', 'count'])


def generate_career_advice(df, target_category=None, target_city=None):
    """
    基于分析结果生成求职建议。
    """
    df = df.copy()
    df['salary_avg'] = (df['salary_min'] + df['salary_max']) / 2

    advice = []

    # 热门技能
    all_skills = extract_skills(df['skills'])
    top_skills = all_skills.head(10)['skill'].tolist()

    advice.append({
        'title': '🔥 热门技能 Top 10',
        'content': '、'.join(top_skills),
        'detail': '掌握这些技能将大幅提升简历竞争力。建议优先学习排名前 5 的技能。',
    })

    # 城市建议
    city_counts = city_distribution(df)
    top_cities = city_counts.head(3)
    advice.append({
        'title': '🏙️ 热门求职城市',
        'content': '、'.join(top_cities['city'].tolist()),
        'detail': f"这三个城市提供了 {top_cities['percentage'].sum():.0f}% 的岗位。"
                  f"其中 {top_cities.iloc[0]['city']} 岗位最多，占比 {top_cities.iloc[0]['percentage']:.0f}%。",
    })

    # 薪资建议
    salary_info = salary_analysis(df)
    advice.append({
        'title': '💰 薪资参考',
        'content': f"平均年薪 {salary_info['overall']['mean']:.0f} 万，中位数 {salary_info['overall']['median']:.0f} 万",
        'detail': f"薪资范围 {salary_info['overall']['min']:.0f} - {salary_info['overall']['max']:.0f} 万。"
                  f"算法工程师和数据科学家薪资较高。",
    })

    # 针对特定岗位的建议
    if target_category and target_category in df['category'].unique():
        cat_df = df[df['category'] == target_category]
        cat_skills = extract_skills(cat_df['skills']).head(5)['skill'].tolist()
        cat_salary = cat_df['salary_avg'].mean()
        advice.append({
            'title': f'🎯 {target_category} 岗位建议',
            'content': f"核心技能: {'、'.join(cat_skills)}",
            'detail': f"该岗位平均年薪 {cat_salary:.0f} 万。"
                      f"建议重点准备这些技能，并在简历中突出相关项目经验。",
        })

    # 针对特定城市的建议
    if target_city and target_city in df['city'].unique():
        city_df = df[df['city'] == target_city]
        city_categories = city_df['category'].value_counts().head(3)
        city_salary = city_df['salary_avg'].mean()
        advice.append({
            'title': f'📍 {target_city} 求职建议',
            'content': f"热门方向: {'、'.join(city_categories.index.tolist())}",
            'detail': f"{target_city} 平均年薪 {city_salary:.0f} 万，"
                      f"共有 {len(city_df)} 个岗位。"
                      f"建议关注 {city_categories.index[0]} 方向。",
        })

    return advice


def experience_analysis(df):
    """
    经验要求分析。
    """
    exp_counts = df['experience'].value_counts().reset_index()
    exp_counts.columns = ['experience', 'count']
    exp_counts['percentage'] = (exp_counts['count'] / exp_counts['count'].sum() * 100).round(1)

    # 经验与薪资关系
    df_copy = df.copy()
    df_copy['salary_avg'] = (df_copy['salary_min'] + df_copy['salary_max']) / 2
    exp_salary = df_copy.groupby('experience')['salary_avg'].mean().reset_index()
    exp_salary.columns = ['experience', 'avg_salary']

    return exp_counts, exp_salary


def education_analysis(df):
    """
    学历要求分析。
    """
    edu_counts = df['education'].value_counts().reset_index()
    edu_counts.columns = ['education', 'count']
    edu_counts['percentage'] = (edu_counts['count'] / edu_counts['count'].sum() * 100).round(1)

    df_copy = df.copy()
    df_copy['salary_avg'] = (df_copy['salary_min'] + df_copy['salary_max']) / 2
    edu_salary = df_copy.groupby('education')['salary_avg'].mean().reset_index()
    edu_salary.columns = ['education', 'avg_salary']

    return edu_counts, edu_salary
