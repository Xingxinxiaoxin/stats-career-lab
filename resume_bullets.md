# 📝 简历要点 — 数据分析平台项目

> 可直接复制到简历中的项目描述，根据实际情况调整。

---

## 项目名称
**A/B 测试分析平台 + 招聘 JD 分析平台**

## 项目描述（中文版）

**A/B 测试分析平台** | Python, Streamlit, scipy, statsmodels
- 基于电商场景构建 A/B 测试全流程分析工具，支持转化率检验、置信区间估计、功效分析与样本量计算
- 使用双样本比例 Z 检验和 Welch's t 检验进行统计推断，结合 Cohen's h 效应量进行功效分析
- 设计业务解释模块，将 p 值、置信区间等统计结论翻译为可执行的业务建议
- 使用 Plotly 构建交互式可视化，支持实时参数调整和多维度数据探索

**招聘 JD 分析平台** | Python, Streamlit, jieba, plotly
- 构建面向求职者的数据岗位市场分析工具，覆盖 5 个岗位方向、6 个城市、50+ 条 JD
- 使用 jieba 分词 + 自定义技能词典进行技能词频分析，实现岗位方向自动分类
- 设计多维度分析模块：技能词频、城市分布、薪资分析、经验学历要求
- 基于数据驱动生成个性化求职建议，包括热门技能推荐和城市选择策略

---

## 项目描述（英文版）

**A/B Testing Analysis Platform** | Python, Streamlit, scipy, statsmodels
- Built a full-process A/B testing analysis tool for e-commerce scenarios, supporting conversion rate testing, confidence interval estimation, power analysis, and sample size calculation
- Conducted statistical inference using two-sample proportion Z-test and Welch's t-test, with Cohen's h effect size for power analysis
- Designed a business interpretation module to translate statistical conclusions (p-value, CI) into actionable business recommendations
- Created interactive visualizations with Plotly, enabling real-time parameter adjustment and multi-dimensional data exploration

**Job Description Analysis Platform** | Python, Streamlit, jieba, plotly
- Developed a data-driven job market analysis tool for data professionals, covering 5 job categories, 6 cities, and 50+ JDs
- Implemented skill keyword extraction using jieba segmentation with custom skill dictionaries, and automatic job category classification
- Designed multi-dimensional analysis modules: skill frequency, city distribution, salary analysis, experience/education requirements
- Generated personalized career recommendations based on data insights, including skill improvement and city selection strategies

---

## 技能关键词（用于简历技能栏）

- **统计分析**: 假设检验、置信区间、功效分析、样本量估计、A/B 测试、Cohen's d/h
- **Python**: pandas, numpy, scipy, statsmodels, scikit-learn, jieba
- **数据可视化**: Plotly, Streamlit, 交互式图表
- **数据处理**: 数据清洗、特征工程、分词处理、词频统计
- **机器学习**: TF-IDF、文本分类（扩展方向）
- **Web 开发**: Streamlit 应用开发、模块化架构设计

---

## 面试常见问题准备

### Q: 为什么选择 Z 检验而不是 t 检验？
A: 对于转化率这类二值指标，样本量足够大时（n > 30），样本比例近似正态分布，适合使用 Z 检验。对于连续型指标（如停留时间），使用 Welch's t 检验，因为它不要求两组方差相等。

### Q: 如何确定实验需要多少样本？
A: 通过功效分析计算。给定显著性水平 α（通常 0.05）、统计功效 1-β（通常 0.8）、最小可检测效应 MDE，可以计算出所需样本量。MDE 越小，所需样本量越大。

### Q: p 值的含义是什么？
A: p 值是在零假设为真的前提下，观察到当前样本结果（或更极端结果）的概率。p 值 < 0.05 表示在 5% 显著性水平下拒绝零假设，认为差异具有统计学意义。

### Q: 置信区间的含义是什么？
A: 95% 置信区间意味着，如果重复实验多次，约 95% 的置信区间会包含真实参数值。置信区间不包含 0 说明差异显著。

### Q: 如何处理多重比较问题？
A: 当同时进行多次检验时，需要对 p 值进行校正（如 Bonferroni 校正），以控制整体犯第一类错误的概率。本项目中每个指标独立检验，暂未涉及多重比较。

### Q: jieba 分词的效果如何保证？
A: 使用自定义技能词典（skill_keywords）进行精准匹配，而非完全依赖 jieba 的通用分词。对于已知技能词汇，直接进行字符串匹配；对于未知文本，使用 jieba 分词后过滤。

---

## 项目链接

- **GitHub**: [待补充]
- **在线演示**: [待补充]
