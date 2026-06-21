"""
A/B 测试分析核心模块
提供转化率分析、z 检验、t 检验、置信区间、功效分析、样本量估计等功能。
"""

import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.power import NormalIndPower, TTestIndPower
from statsmodels.stats.proportion import proportions_ztest


def get_group_stats(df, group_col='group', metric_col='converted'):
    """
    计算各组基本统计量。

    Returns:
        dict: 包含 control 和 treatment 的统计信息
    """
    control = df[df[group_col] == 'control'][metric_col]
    treatment = df[df[group_col] == 'treatment'][metric_col]

    stats_dict = {
        'control': {
            'n': len(control),
            'mean': control.mean(),
            'std': control.std(),
            'sum': control.sum(),
        },
        'treatment': {
            'n': len(treatment),
            'mean': treatment.mean(),
            'std': treatment.std(),
            'sum': treatment.sum(),
        },
    }

    # 计算 uplift
    if stats_dict['control']['mean'] > 0:
        stats_dict['uplift'] = (stats_dict['treatment']['mean'] - stats_dict['control']['mean']) / stats_dict['control']['mean']
    else:
        stats_dict['uplift'] = 0

    stats_dict['absolute_diff'] = stats_dict['treatment']['mean'] - stats_dict['control']['mean']

    return stats_dict


def z_test_proportions(df, group_col='group', metric_col='converted', alpha=0.05):
    """
    双样本比例 z 检验（适用于转化率等二值指标）。

    Returns:
        dict: z_stat, p_value, significant, alpha
    """
    control = df[df[group_col] == 'control'][metric_col]
    treatment = df[df[group_col] == 'treatment'][metric_col]

    if len(control) == 0 or len(treatment) == 0:
        raise ValueError("对照组或实验组样本量为 0，无法进行检验。")

    unique_vals = set(df[metric_col].dropna().unique())
    if not unique_vals.issubset({0, 1, 0.0, 1.0, True, False}):
        raise ValueError(f"converted 列应为 0/1，但发现其他值: {unique_vals - {0, 1, 0.0, 1.0, True, False}}")

    count = np.array([treatment.sum(), control.sum()])
    nobs = np.array([len(treatment), len(control)])

    z_stat, p_value = proportions_ztest(count, nobs, alternative='two-sided')

    return {
        'z_stat': z_stat,
        'p_value': p_value,
        'significant': p_value < alpha,
        'alpha': alpha,
    }


def t_test_continuous(df, group_col='group', metric_col='session_time', alpha=0.05):
    """
    独立样本 t 检验（适用于连续型指标，如停留时间、消费金额）。

    Returns:
        dict: t_stat, p_value, significant, alpha
    """
    control = df[df[group_col] == 'control'][metric_col].dropna()
    treatment = df[df[group_col] == 'treatment'][metric_col].dropna()

    if len(control) == 0 or len(treatment) == 0:
        raise ValueError("对照组或实验组样本量为 0，无法进行检验。")

    t_stat, p_value = stats.ttest_ind(treatment, control, equal_var=False)

    return {
        't_stat': t_stat,
        'p_value': p_value,
        'significant': p_value < alpha,
        'alpha': alpha,
    }


def mannwhitney_revenue(df, group_col='group', metric_col='revenue'):
    """
    Mann-Whitney U 检验（适用于偏态收入数据）。

    Returns:
        dict: u_stat, p_value
    """
    control = df[df[group_col] == 'control'][metric_col].dropna()
    treatment = df[df[group_col] == 'treatment'][metric_col].dropna()

    if len(control) == 0 or len(treatment) == 0:
        raise ValueError("对照组或实验组样本量为 0，无法进行检验。")

    u_stat, p_value = stats.mannwhitneyu(treatment, control, alternative='two-sided')

    return {
        'u_stat': u_stat,
        'p_value': p_value,
        'arpu_control': control.mean(),
        'arpu_treatment': treatment.mean(),
        'aov_control': control[control > 0].mean() if (control > 0).any() else 0,
        'aov_treatment': treatment[treatment > 0].mean() if (treatment > 0).any() else 0,
    }


def confidence_interval_proportion(df, group_col='group', metric_col='converted', confidence=0.95):
    """
    计算各组转化率的置信区间（正态近似法）。
    CI 下界不小于 0，上界不大于 1。

    Returns:
        dict: control 和 treatment 的置信区间，以及差异的置信区间
    """
    results = {}
    warnings = []
    for group_name in ['control', 'treatment']:
        data = df[df[group_col] == group_name][metric_col]
        p = data.mean()
        n = len(data)
        z = stats.norm.ppf(1 - (1 - confidence) / 2)
        se = np.sqrt(p * (1 - p) / n)
        ci_lower = max(0.0, p - z * se)
        ci_upper = min(1.0, p + z * se)

        # 小样本 / 极端转化率警告
        if n < 30:
            warnings.append(f"{group_name} 组样本量 {n} < 30，正态近似可能不稳定。")
        if p < 0.01 or p > 0.99:
            warnings.append(f"{group_name} 组转化率 {p:.4f} 极端，正态近似可能不稳定。")

        results[group_name] = {
            'proportion': p,
            'ci_lower': ci_lower,
            'ci_upper': ci_upper,
            'se': se,
        }

    # 差异的置信区间
    p_diff = results['treatment']['proportion'] - results['control']['proportion']
    se_diff = np.sqrt(results['control']['se'] ** 2 + results['treatment']['se'] ** 2)
    z = stats.norm.ppf(1 - (1 - confidence) / 2)
    results['diff'] = {
        'estimate': p_diff,
        'ci_lower': p_diff - z * se_diff,
        'ci_upper': p_diff + z * se_diff,
    }
    results['warnings'] = warnings

    return results


def sample_size_estimation(baseline_rate, mde, alpha=0.05, power=0.8):
    """
    估计所需样本量。

    Args:
        baseline_rate: 基线转化率（如 0.12）
        mde: 最小可检测效应（相对提升，如 0.1 表示 10% 相对提升）
        alpha: 显著性水平
        power: 统计功效

    Returns:
        int: 每组所需样本量

    Raises:
        ValueError: 当 MDE 导致目标转化率超过 100%
    """
    if baseline_rate * (1 + mde) >= 1.0:
        raise ValueError(
            f"MDE={mde:.0%} 过大，目标转化率 {baseline_rate * (1 + mde):.2%} 超过 100%，请减小 MDE。"
        )

    effect_size = 2 * (np.arcsin(np.sqrt(baseline_rate * (1 + mde))) - np.arcsin(np.sqrt(baseline_rate)))
    analysis = NormalIndPower()
    sample_size = analysis.solve_power(effect_size=effect_size, alpha=alpha, power=power, alternative='two-sided')
    return int(np.ceil(sample_size))


def power_analysis(baseline_rate, effect_sizes, alpha=0.05, n_per_group=None):
    """
    功效分析：给定样本量，计算不同 effect size 下的统计功效。

    Returns:
        pd.DataFrame: effect_size 和对应的 power

    Raises:
        ValueError: 当某个 mde 导致目标转化率超过 100%
    """
    for mde in effect_sizes:
        if baseline_rate * (1 + mde) >= 1.0:
            raise ValueError(
                f"MDE={mde:.0%} 过大，目标转化率 {baseline_rate * (1 + mde):.2%} 超过 100%。"
            )

    analysis = NormalIndPower()

    if n_per_group is None:
        n_per_group = [1000, 2000, 3000, 5000, 8000, 10000]

    results = []
    for n in (n_per_group if isinstance(n_per_group, list) else [n_per_group]):
        for mde in effect_sizes:
            effect_size = 2 * (np.arcsin(np.sqrt(baseline_rate * (1 + mde))) - np.arcsin(np.sqrt(baseline_rate)))
            power = analysis.solve_power(effect_size=effect_size, nobs1=n, alpha=alpha, alternative='two-sided')
            results.append({
                'sample_size': n,
                'mde': mde,
                'effect_size': effect_size,
                'power': round(power, 4),
            })

    return pd.DataFrame(results)


def power_curve(baseline_rate, mde, alpha=0.05, sample_sizes=None):
    """
    绘制功效曲线所需数据：样本量 vs 统计功效。

    Returns:
        pd.DataFrame: sample_size 和 power

    Raises:
        ValueError: 当 MDE 导致目标转化率超过 100%
    """
    if baseline_rate * (1 + mde) >= 1.0:
        raise ValueError(
            f"MDE={mde:.0%} 过大，目标转化率 {baseline_rate * (1 + mde):.2%} 超过 100%，请减小 MDE。"
        )

    if sample_sizes is None:
        sample_sizes = list(range(100, 20001, 100))

    effect_size = 2 * (np.arcsin(np.sqrt(baseline_rate * (1 + mde))) - np.arcsin(np.sqrt(baseline_rate)))
    analysis = NormalIndPower()

    results = []
    for n in sample_sizes:
        power = analysis.solve_power(effect_size=effect_size, nobs1=n, alpha=alpha, alternative='two-sided')
        results.append({'sample_size': n, 'power': round(power, 4)})

    return pd.DataFrame(results)


def business_interpretation(stats_dict, z_result, ci_result, confidence=0.95):
    """
    将统计结论翻译为业务语言。

    Returns:
        dict: 包含结论、建议等
    """
    interp = {}
    alpha = z_result.get('alpha', 0.05)
    ci_pct = f"{confidence:.0%}"

    # 结论
    if z_result['significant']:
        if stats_dict['uplift'] > 0:
            interp['conclusion'] = '实验组显著优于对照组'
            interp['detail'] = (
                f"实验组转化率（{stats_dict['treatment']['mean']:.2%}）显著高于"
                f"对照组（{stats_dict['control']['mean']:.2%}），"
                f"p = {z_result['p_value']:.4f} < {alpha}。"
                f"绝对提升 {stats_dict['absolute_diff']:.2%}，"
                f"相对提升 {stats_dict['uplift']:.2%}。"
            )
            interp['recommendation'] = '建议全量上线实验方案，预计可带来显著的业务增长。'
        else:
            interp['conclusion'] = '实验组显著劣于对照组'
            interp['detail'] = (
                f"实验组转化率（{stats_dict['treatment']['mean']:.2%}）显著低于"
                f"对照组（{stats_dict['control']['mean']:.2%}），"
                f"p = {z_result['p_value']:.4f} < {alpha}。"
            )
            interp['recommendation'] = '建议回滚实验方案，回归旧版本。'
    else:
        interp['conclusion'] = '实验组与对照组无显著差异'
        interp['detail'] = (
            f"p = {z_result['p_value']:.4f} ≥ {alpha}，无法拒绝零假设。"
            f"当前样本量可能不足以检测到 {stats_dict['uplift']:.2%} 的差异。"
        )
        interp['recommendation'] = '建议延长实验时间增加样本量，或重新评估实验方案。'

    # 置信区间解读
    ci = ci_result['diff']
    interp['ci_interpretation'] = (
        f"转化率差异的 {ci_pct} 置信区间为 [{ci['ci_lower']:.4f}, {ci['ci_upper']:.4f}]。"
    )
    if ci['ci_lower'] > 0:
        interp['ci_interpretation'] += '区间不包含 0，确认实验组优于对照组。'
    elif ci['ci_upper'] < 0:
        interp['ci_interpretation'] += '区间不包含 0，确认实验组劣于对照组。'
    else:
        interp['ci_interpretation'] += '区间包含 0，差异不显著。'

    return interp
