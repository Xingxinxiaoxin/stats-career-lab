"""
核心功能单元测试
运行: python -m pytest tests/ -v
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import pandas as pd
import numpy as np
import pytest


# ========== A/B 测试模块测试 ==========

class TestZTestProportions:
    """z_test_proportions 正常返回 p_value。"""

    def test_normal_case(self):
        from modules.ab_test import z_test_proportions
        from modules.sample_data import generate_ab_data
        df = generate_ab_data(seed=42)
        result = z_test_proportions(df)
        assert 'p_value' in result
        assert 'z_stat' in result
        assert isinstance(result['p_value'], float)
        assert 0 <= result['p_value'] <= 1

    def test_custom_alpha(self):
        from modules.ab_test import z_test_proportions
        from modules.sample_data import generate_ab_data
        df = generate_ab_data(seed=42)
        result = z_test_proportions(df, alpha=0.10)
        assert result['alpha'] == 0.10

    def test_empty_group_raises(self):
        from modules.ab_test import z_test_proportions
        df = pd.DataFrame({'group': ['control'] * 10, 'converted': [1] * 10})
        with pytest.raises(ValueError, match="样本量为 0"):
            z_test_proportions(df)


class TestGenerateCareerAdvice:
    """generate_career_advice 不报 salary_avg 错误。"""

    def test_no_key_error(self):
        from modules.jd_analysis import generate_career_advice
        from modules.sample_data import generate_jd_data
        df = generate_jd_data(seed=42)
        # 不应抛出 KeyError: 'salary_avg'
        advice = generate_career_advice(df)
        assert isinstance(advice, list)
        assert len(advice) >= 3

    def test_with_target(self):
        from modules.jd_analysis import generate_career_advice
        from modules.sample_data import generate_jd_data
        df = generate_jd_data(seed=42)
        advice = generate_career_advice(df, target_category='数据分析师', target_city='北京')
        assert any('数据分析师' in a['title'] for a in advice)
        assert any('北京' in a['title'] for a in advice)


class TestSalaryAnalysis:
    """salary_analysis 返回 overall/by_category/by_city。"""

    def test_keys(self):
        from modules.jd_analysis import salary_analysis
        from modules.sample_data import generate_jd_data
        df = generate_jd_data(seed=42)
        result = salary_analysis(df)
        assert 'overall' in result
        assert 'by_category' in result
        assert 'by_city' in result
        assert 'mean' in result['overall']
        assert 'median' in result['overall']


class TestSampleSizeEstimation:
    """sample_size_estimation 返回正整数。"""

    def test_normal_case(self):
        from modules.ab_test import sample_size_estimation
        n = sample_size_estimation(0.12, 0.10)
        assert isinstance(n, int)
        assert n > 0

    def test_mde_too_large(self):
        from modules.ab_test import sample_size_estimation
        with pytest.raises(ValueError, match="MDE.*过大"):
            sample_size_estimation(0.80, 0.50)


class TestMannWhitneyRevenue:
    """mannwhitney_revenue 正常返回。"""

    def test_normal_case(self):
        from modules.ab_test import mannwhitney_revenue
        from modules.sample_data import generate_ab_data
        df = generate_ab_data(seed=42)
        result = mannwhitney_revenue(df)
        assert 'u_stat' in result
        assert 'p_value' in result
        assert 'arpu_control' in result
        assert 'aov_control' in result


class TestExtractSkillsFromText:
    """extract_skills_from_text 正常返回。"""

    def test_normal_case(self):
        from modules.jd_analysis import extract_skills_from_text
        texts = pd.Series(['Python SQL 机器学习', 'Java Spring 微服务', 'Python PyTorch 深度学习'])
        result = extract_skills_from_text(texts, top_n=10)
        assert len(result) > 0
        assert 'keyword' in result.columns
        assert 'count' in result.columns

    def test_keyword_rename_for_plot(self):
        """keyword_df rename 后可直接传给 plot_skill_bar。"""
        from modules.jd_analysis import extract_skills_from_text
        from modules.jd_visuals import plot_skill_bar
        texts = pd.Series(['Python SQL 机器学习', 'Java Spring 微服务', 'Python PyTorch 深度学习'])
        keyword_df = extract_skills_from_text(texts, top_n=10)
        # 模拟页面中的 rename 操作
        keyword_df = keyword_df.rename(columns={'keyword': 'skill'})
        assert 'skill' in keyword_df.columns
        # plot_skill_bar 应不报错
        fig = plot_skill_bar(keyword_df, top_n=10)
        assert fig is not None


class TestValidateAbData:
    """_validate_ab_data 大小写归一化 + converted 字符串转换。"""

    def test_case_normalization(self):
        from pages.page_ab_test import _validate_ab_data
        df = pd.DataFrame({
            'group': ['Control'] * 5 + ['Treatment'] * 5,
            'converted': [1, 0, 1, 0, 1, 0, 1, 0, 1, 0],
        })
        result, err = _validate_ab_data(df)
        assert err is None
        assert set(result['group'].unique()) == {'control', 'treatment'}

    def test_string_converted(self):
        from pages.page_ab_test import _validate_ab_data
        df = pd.DataFrame({
            'group': ['control'] * 5 + ['treatment'] * 5,
            'converted': ['1', '0', '1', '0', '1', '0', '1', '0', '1', '0'],
        })
        result, err = _validate_ab_data(df)
        assert err is None
        assert result['converted'].dtype in [int, 'int32', 'int64']


class TestValidateJdData:
    """_validate_jd_data salary 校验。"""

    def test_salary_coerce(self):
        from pages.page_jd_analysis import _validate_jd_data
        df = pd.DataFrame({
            'title': ['分析师'], 'company': ['A'], 'city': ['北京'],
            'salary_min': ['abc'], 'salary_max': [20],
        })
        _, err = _validate_jd_data(df)
        assert err is not None
        assert '无法解析' in err

    def test_salary_min_gt_max(self):
        from pages.page_jd_analysis import _validate_jd_data
        df = pd.DataFrame({
            'title': ['分析师'], 'company': ['A'], 'city': ['北京'],
            'salary_min': [30], 'salary_max': [10],
        })
        _, err = _validate_jd_data(df)
        assert err is not None
        assert 'salary_min > salary_max' in err


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
