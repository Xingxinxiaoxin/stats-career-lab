# Stats Career Lab：A/B 测试与数据岗位市场分析平台

一个面向统计学学生的数据分析作品集项目，基于 Python + Streamlit 构建，覆盖产品 A/B 测试评估与招聘 JD 市场分析两个典型数据分析场景。

---

## 项目简介

本项目包含两个核心分析模块：

- **A/B 测试分析平台**：模拟电商页面改版实验，提供转化率检验、置信区间估计、功效分析、样本量估计、收入指标分析（ARPU / AOV）和业务解释，帮助产品团队科学评估实验效果。
- **招聘 JD 分析平台**：面向求职者的数据岗位市场分析工具，提供技能词频提取、岗位方向分类、城市分布、薪资分析和个性化求职建议。

两个模块均支持 CSV 上传自定义数据，内置字段校验和边界条件保护，并配备 pytest 单元测试。

## 核心功能

### A/B 测试分析

| 功能 | 说明 |
|------|------|
| 数据概览 | 实验组 / 对照组样本量、转化率、Uplift |
| Z 检验 | 双样本比例 Z 检验（statsmodels proportions_ztest） |
| T 检验 | Welch's t 检验（不要求方差齐性） |
| Mann-Whitney U | 偏态收入数据的非参数检验 |
| 置信区间 | 转化率差异的置信区间（支持自定义置信水平） |
| 功效分析 | 功效曲线、样本量计算器 |
| 收入指标 | ARPU（全用户平均收入）、AOV（已转化用户平均订单金额） |
| 业务解释 | 统计结论 → 业务语言翻译 |
| CSV 上传 | 支持上传自定义数据，含字段校验 |

### 招聘 JD 分析

| 功能 | 说明 |
|------|------|
| 技能词频 | 技能词典精准匹配 + jieba 分词，柱状图与气泡图 |
| JD 原文关键词 | 从 title + skills + jd_text 中提取关键词 |
| 岗位分类 | 数据分析师、数据科学家、算法工程师等方向自动分类 |
| 城市分布 | 各城市岗位数量与占比（柱状图 + 饼图） |
| 薪资分析 | 按岗位方向 / 城市 / 经验 / 学历多维度对比 |
| 求职建议 | 基于数据的个性化技能提升与求职策略 |
| CSV 上传 | 支持上传自定义 JD 数据（自动生成 category 和 skills） |

## 项目截图

![A/B 测试概览](assets/ab_overview.png)

![A/B 统计检验与业务解释](assets/ab_result.png)

![招聘 JD 市场分析](assets/jd_market.png)

![个性化求职建议](assets/jd_advice.png)

## 技术栈

| 技术 | 用途 |
|------|------|
| Python | 核心编程语言 |
| Streamlit | Web 应用框架 |
| pandas / numpy | 数据处理与数值计算 |
| scipy | 统计检验（t 检验、Mann-Whitney U） |
| statsmodels | 比例检验（proportions_ztest）、功效分析（NormalIndPower） |
| plotly | 交互式可视化图表 |
| jieba | 中文分词 |
| pytest | 单元测试框架 |

## 快速开始

```bash
# 安装依赖
pip install -r requirements.txt

# 运行应用
streamlit run app.py
```

浏览器打开 `http://localhost:8501` 即可使用。

## 项目结构

```
ab-jd-analytics/
├── app.py                    # Streamlit 主入口
├── requirements.txt          # 依赖包列表
├── README.md                 # 项目说明（本文件）
├── project_report.md         # 项目技术报告
├── resume_bullets.md         # 简历要点与面试问答
├── modules/
│   ├── ab_test.py            # A/B 测试核心逻辑
│   ├── ab_visuals.py         # A/B 测试可视化
│   ├── jd_analysis.py        # JD 分析核心逻辑
│   ├── jd_visuals.py         # JD 分析可视化
│   └── sample_data.py        # 样例数据生成
├── data/
│   ├── ab_sample.csv         # A/B 测试样例数据
│   └── jd_sample.csv         # 招聘 JD 样例数据
├── pages/
│   ├── page_ab_test.py       # A/B 测试页面
│   └── page_jd_analysis.py   # JD 分析页面
├── tests/
│   └── test_core.py          # 单元测试
└── assets/
    └── *.png                 # 项目截图
```

## 内置样例数据

### A/B 测试数据
- **场景**：电商页面改版实验（新版 CTA 按钮 + 页面布局）
- **样本量**：对照组 5000 + 实验组 5000（共 10000 条）
- **字段**：user_id, group, converted, session_time, page_views, revenue

### 招聘 JD 数据
- **岗位方向**：数据分析师、数据科学家、算法工程师、后端开发、产品经理
- **城市**：北京、上海、深圳、杭州、广州、成都
- **字段**：title, company, city, category, salary_min, salary_max, skills, experience, education

两个模块均支持通过页面上传 CSV 文件，使用自己的数据进行分析。

## 项目亮点

- **完整统计分析流程**：比例 Z 检验、Welch's t 检验、置信区间估计、功效分析、样本量估计
- **收入指标深度分析**：ARPU、AOV、Mann-Whitney U 非参数检验，适配偏态分布数据
- **招聘 JD 文本分析**：技能词频、岗位方向分类、城市分布、薪资多维对比
- **工程完整性**：CSV 上传、字段校验、边界条件处理、pytest 单元测试（15 个用例）
- **适合统计学学生**：展示假设检验、功效分析、业务解释和数据产品化能力

## 简历描述

基于 Python、Streamlit、pandas、scipy、statsmodels 和 plotly 构建交互式数据分析平台，实现 A/B 测试转化率检验、置信区间、功效分析、样本量估计、收入指标分析，以及招聘 JD 技能词频、岗位方向、城市分布和薪资分析；支持 CSV 上传、字段校验和 pytest 单元测试，体现统计分析、业务解释和数据产品化能力。

## 适用场景

- 统计学课程项目展示
- 数据分析简历作品集
- A/B 测试方法学习与实践
- 求职市场趋势分析参考

---

# English Version

## Stats Career Lab: A/B Testing and Data Job Market Analytics Platform

A portfolio project for statistics students, built with Python + Streamlit, covering two core data analysis scenarios: product A/B test evaluation and data job market analysis.

## Project Overview

This project provides two interactive analysis modules:

- **A/B Testing Analysis Platform**: Simulates an e-commerce page redesign experiment, offering conversion rate testing, confidence interval estimation, power analysis, sample size calculation, revenue metrics (ARPU / AOV), and business interpretation — helping product teams make data-driven decisions.
- **Job Description (JD) Analysis Platform**: A job market analytics tool for data professionals, featuring skill keyword extraction, job category classification, city distribution, salary analysis, and personalized career advice.

Both modules support CSV upload with field validation and boundary condition checks, backed by pytest unit tests.

## Key Features

### A/B Testing Analysis

- **Data Overview**: Control / treatment group sample sizes, conversion rates, uplift
- **Z-Test**: Two-sample proportion Z-test (statsmodels proportions_ztest)
- **T-Test**: Welch's t-test (no equal variance assumption)
- **Mann-Whitney U**: Non-parametric test for skewed revenue data
- **Confidence Intervals**: Conversion rate difference CI with configurable confidence level
- **Power Analysis**: Power curve visualization, sample size calculator
- **Revenue Metrics**: ARPU (Average Revenue Per User), AOV (Average Order Value)
- **Business Interpretation**: Translates statistical conclusions into actionable business language
- **CSV Upload**: Upload custom A/B test data with field validation

### Job Description Analysis

- **Skill Frequency**: Skill dictionary matching + jieba segmentation, bar chart and bubble chart
- **JD Text Keywords**: Extract keywords from title + skills + jd_text
- **Job Classification**: Automatic categorization (Data Analyst, Data Scientist, ML Engineer, etc.)
- **City Distribution**: Job count and share by city (bar chart + pie chart)
- **Salary Analysis**: Multi-dimensional comparison by job category, city, experience, and education
- **Career Advice**: Personalized skill improvement and job search recommendations
- **CSV Upload**: Upload custom JD data with automatic category and skill extraction

## Screenshots

![A/B Testing Overview](assets/ab_overview.png)

![A/B Statistical Testing and Business Interpretation](assets/ab_result.png)

![Job Market Analysis](assets/jd_market.png)

![Personalized Career Advice](assets/jd_advice.png)

## Tech Stack

| Technology | Purpose |
|------------|---------|
| Python | Core language |
| Streamlit | Web application framework |
| pandas / numpy | Data processing and numerical computation |
| scipy | Statistical testing (t-test, Mann-Whitney U) |
| statsmodels | Proportion test (proportions_ztest), power analysis (NormalIndPower) |
| plotly | Interactive visualizations |
| jieba | Chinese text segmentation |
| pytest | Unit testing framework |

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run the application
streamlit run app.py
```

Open `http://localhost:8501` in your browser.

## Project Structure

```
ab-jd-analytics/
├── app.py                    # Streamlit entry point
├── requirements.txt          # Dependencies
├── README.md                 # Project documentation (this file)
├── project_report.md         # Technical report
├── resume_bullets.md         # Resume bullets and interview Q&A
├── modules/
│   ├── ab_test.py            # A/B testing core logic
│   ├── ab_visuals.py         # A/B testing visualizations
│   ├── jd_analysis.py        # JD analysis core logic
│   ├── jd_visuals.py         # JD analysis visualizations
│   └── sample_data.py        # Sample data generation
├── data/
│   ├── ab_sample.csv         # A/B test sample data
│   └── jd_sample.csv         # JD sample data
├── pages/
│   ├── page_ab_test.py       # A/B testing page
│   └── page_jd_analysis.py   # JD analysis page
├── tests/
│   └── test_core.py          # Unit tests
└── assets/
    └── *.png                 # Screenshots
```

## Sample Data

### A/B Test Data
- **Scenario**: E-commerce page redesign experiment (new CTA button and layout)
- **Sample Size**: 5,000 control + 5,000 treatment (10,000 total)
- **Fields**: user_id, group, converted, session_time, page_views, revenue

### Job Description Data
- **Job Categories**: Data Analyst, Data Scientist, ML Engineer, Backend Developer, Product Manager
- **Cities**: Beijing, Shanghai, Shenzhen, Hangzhou, Guangzhou, Chengdu
- **Fields**: title, company, city, category, salary_min, salary_max, skills, experience, education

Both modules support uploading custom CSV files for analysis.

## Highlights

- **End-to-end statistical inference**: Proportion Z-test, Welch's t-test, confidence intervals, power analysis, sample size estimation
- **Revenue metric analysis**: ARPU, AOV, Mann-Whitney U test for skewed distributions
- **JD text analytics**: Skill frequency extraction, job category classification, city and salary analysis
- **Engineering completeness**: CSV upload, field validation, boundary condition handling, 15 pytest unit tests
- **Designed for statistics students**: Demonstrates hypothesis testing, power analysis, business interpretation, and data product skills

## Resume Description

Built an interactive data analytics platform with Python, Streamlit, pandas, scipy, statsmodels, and plotly, implementing A/B testing (conversion rate Z-test, confidence intervals, power analysis, sample size estimation, revenue metrics with Mann-Whitney U test) and job market analytics (skill frequency, job classification, city distribution, salary analysis); supports CSV upload with field validation and pytest unit tests, demonstrating statistical inference, business interpretation, and data product engineering skills.

## Use Cases

- Statistics course project showcase
- Data analytics portfolio piece
- A/B testing methodology learning
- Job market trend analysis reference
