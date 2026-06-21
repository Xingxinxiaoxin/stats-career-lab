"""
样例数据生成模块
生成 A/B 测试和招聘 JD 的模拟数据，供平台演示使用。
"""

import numpy as np
import pandas as pd


def generate_ab_data(n_control=5000, n_treatment=5000, seed=42):
    """
    生成 A/B 测试样例数据（电商页面改版场景）。

    场景说明：
    - 对照组：旧版商品详情页，转化率约 12%
    - 实验组：新版商品详情页（优化了 CTA 按钮和页面布局），转化率约 15%

    Returns:
        pd.DataFrame: 包含 user_id, group, converted, session_time, page_views, revenue
    """
    np.random.seed(seed)

    # 对照组
    control_converted = np.random.binomial(1, 0.12, n_control)
    control_time = np.random.exponential(180, n_control) + 30  # 停留时间（秒）
    control_views = np.random.poisson(4, n_control) + 1  # 浏览页面数
    control_revenue = control_converted * (np.random.exponential(80, n_control) + 20)

    # 实验组
    treatment_converted = np.random.binomial(1, 0.15, n_treatment)
    treatment_time = np.random.exponential(200, n_treatment) + 35
    treatment_views = np.random.poisson(5, n_treatment) + 1
    treatment_revenue = treatment_converted * (np.random.exponential(90, n_treatment) + 25)

    df = pd.DataFrame({
        'user_id': range(1, n_control + n_treatment + 1),
        'group': ['control'] * n_control + ['treatment'] * n_treatment,
        'converted': np.concatenate([control_converted, treatment_converted]),
        'session_time': np.concatenate([control_time, treatment_time]).round(1),
        'page_views': np.concatenate([control_views, treatment_views]),
        'revenue': np.concatenate([control_revenue, treatment_revenue]).round(2),
    })

    return df


def generate_jd_data(seed=42):
    """
    生成招聘 JD 样例数据。

    覆盖岗位方向：数据分析师、数据科学家、算法工程师、后端开发、产品经理
    覆盖城市：北京、上海、深圳、杭州、广州、成都
    """
    np.random.seed(seed)

    categories = {
        '数据分析师': {
            'titles': ['数据分析师', 'BI 分析师', '业务分析师', '经营分析师', '策略分析师'],
            'skills': ['SQL', 'Python', 'Excel', 'Tableau', 'PowerBI', '数据可视化', 'A/B测试', '统计分析',
                       '业务理解', '数据仓库', 'Hive', 'Spark', '指标体系', '用户画像'],
            'salary_range': (10, 30),
            'companies': ['字节跳动', '美团', '京东', '快手', '小红书', '哔哩哔哩', '网易', '滴滴',
                          '贝壳找房', '好未来', '得物', '携程', '拼多多', '蚂蚁集团'],
        },
        '数据科学家': {
            'titles': ['数据科学家', '高级数据分析师', '量化分析师', '数据挖掘工程师'],
            'skills': ['Python', 'R', 'SQL', '机器学习', '深度学习', 'TensorFlow', 'PyTorch',
                       '统计建模', '因果推断', 'A/B测试', '特征工程', 'XGBoost', 'NLP', '推荐系统'],
            'salary_range': (20, 50),
            'companies': ['字节跳动', '阿里巴巴', '腾讯', '美团', '百度', '华为', '蚂蚁集团',
                          '商汤科技', '旷视科技', '滴滴', '快手', '小红书'],
        },
        '算法工程师': {
            'titles': ['算法工程师', '机器学习工程师', 'NLP工程师', '推荐算法工程师', 'CV工程师'],
            'skills': ['Python', 'C++', 'PyTorch', 'TensorFlow', '深度学习', '机器学习',
                       'NLP', 'CV', '推荐系统', 'Transformer', '大模型', 'LLM', '分布式训练',
                       '模型压缩', 'CUDA', 'Spark', '特征工程'],
            'salary_range': (25, 60),
            'companies': ['阿里巴巴', '腾讯', '字节跳动', '百度', '华为', '美团', '商汤科技',
                          '旷视科技', '蚂蚁集团', '滴滴', '网易', '快手'],
        },
        '后端开发': {
            'titles': ['后端开发工程师', 'Java开发工程师', 'Go开发工程师', 'Python开发工程师'],
            'skills': ['Java', 'Go', 'Python', 'Spring', 'MySQL', 'Redis', 'Kafka', 'Docker',
                       'Kubernetes', '微服务', '分布式系统', 'Linux', 'Git', 'RESTful', 'gRPC'],
            'salary_range': (15, 45),
            'companies': ['字节跳动', '阿里巴巴', '腾讯', '美团', '京东', '百度', '快手',
                          '拼多多', '网易', '滴滴', '小米', 'OPPO'],
        },
        '产品经理': {
            'titles': ['产品经理', '高级产品经理', '数据产品经理', '策略产品经理', '商业化产品经理'],
            'skills': ['需求分析', '用户研究', '数据分析', 'SQL', 'Axure', 'Figma', '项目管理',
                       '竞品分析', 'A/B测试', 'PRD', '敏捷开发', '商业思维', '用户增长'],
            'salary_range': (15, 40),
            'companies': ['字节跳动', '腾讯', '美团', '阿里巴巴', '快手', '小红书', '哔哩哔哩',
                          '京东', '拼多多', '滴滴', '网易', '得物'],
        },
    }

    cities = ['北京', '上海', '深圳', '杭州', '广州', '成都']
    city_weights = [0.25, 0.22, 0.18, 0.15, 0.10, 0.10]
    educations = ['本科', '硕士', '博士']
    edu_weights = [0.5, 0.4, 0.1]
    experiences = ['应届生', '1-3年', '3-5年', '5-10年', '10年以上']
    exp_weights = [0.15, 0.30, 0.30, 0.20, 0.05]

    records = []
    jd_id = 1

    for category, info in categories.items():
        n_jds = np.random.randint(15, 25)  # 每个类别 15-25 条 JD
        for _ in range(n_jds):
            city = np.random.choice(cities, p=city_weights)
            title = np.random.choice(info['titles'])
            company = np.random.choice(info['companies'])

            # 薪资（万元/年）
            salary_low = np.random.randint(info['salary_range'][0], info['salary_range'][1] - 5)
            salary_high = salary_low + np.random.randint(5, 20)
            # 城市薪资调整
            city_factor = {'北京': 1.1, '上海': 1.05, '深圳': 1.0, '杭州': 0.95, '广州': 0.85, '成都': 0.8}
            salary_low = int(salary_low * city_factor[city])
            salary_high = int(salary_high * city_factor[city])

            # 技能（随机选 4-8 个）
            n_skills = np.random.randint(4, 9)
            skills = list(np.random.choice(info['skills'], size=min(n_skills, len(info['skills'])), replace=False))

            education = np.random.choice(educations, p=edu_weights)
            experience = np.random.choice(experiences, p=exp_weights)

            records.append({
                'jd_id': jd_id,
                'title': title,
                'company': company,
                'city': city,
                'category': category,
                'salary_min': salary_low,
                'salary_max': salary_high,
                'skills': '、'.join(skills),
                'experience': experience,
                'education': education,
            })
            jd_id += 1

    return pd.DataFrame(records)


def save_sample_data(data_dir='data'):
    """将样例数据保存为 CSV 文件。"""
    import os
    os.makedirs(data_dir, exist_ok=True)

    ab_df = generate_ab_data()
    ab_df.to_csv(os.path.join(data_dir, 'ab_sample.csv'), index=False, encoding='utf-8-sig')

    jd_df = generate_jd_data()
    jd_df.to_csv(os.path.join(data_dir, 'jd_sample.csv'), index=False, encoding='utf-8-sig')

    return ab_df, jd_df


if __name__ == '__main__':
    ab_df, jd_df = save_sample_data()
    print(f"A/B 测试数据: {len(ab_df)} 条")
    print(f"招聘 JD 数据: {len(jd_df)} 条")
