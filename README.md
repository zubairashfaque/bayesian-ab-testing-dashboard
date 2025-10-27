# 🎯 Bayesian A/B Testing Dashboard

Production-grade Bayesian A/B testing framework with interactive dashboard for analyzing mobile game experiments. Built with PyMC, ArviZ, and Streamlit.

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![PyMC 5.25.1](https://img.shields.io/badge/PyMC-5.25.1-orange.svg)](https://www.pymc.io/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.50.0-red.svg)](https://streamlit.io/)
[![Tests](https://img.shields.io/badge/tests-46%20passing-brightgreen.svg)](tests/)

---

## 📋 Table of Contents

- [Project Overview](#-project-overview)
- [Quick Start](#-quick-start)
- [Dashboard Features](#-dashboard-features)
- [Architecture](#-architecture)
- [Key Concepts](#-key-concepts-explained)
- [Technology Stack](#-technology-stack)
- [Development](#-development)
- [Documentation](#-documentation)

---

## 🎯 Project Overview

### The Experiment

Mobile game company **Tactile Entertainment** conducted an A/B test on their hit game **Cookie Cats** to determine whether moving a forced wait time (gate) from level 30 to level 40 would improve player retention.

### Dataset: Cookie Cats Mobile Game A/B Test

- **Source**: [Kaggle Dataset](https://www.kaggle.com/datasets/yufengsui/mobile-games-ab-testing)
- **Size**: 90,189 players
- **Variants**:
  - **Control (gate_30)**: 44,700 players - gate at level 30
  - **Treatment (gate_40)**: 45,489 players - gate at level 40
- **Metrics**:
  - 1-day retention rate
  - 7-day retention rate
  - Total game rounds played

### Why Bayesian A/B Testing?

| Aspect | Bayesian | Frequentist |
|--------|----------|-------------|
| **Interpretation** | "94% probability B is better" ✅ | "p-value = 0.03" ❌ |
| **Stopping Rules** | Can peek anytime | Must define upfront |
| **Prior Knowledge** | Incorporates historical data | Ignores prior info |
| **Uncertainty** | Full posterior distribution | Point estimate + CI |
| **Business Questions** | Direct probability statements | Indirect inference |

**Key Advantages:**
- ✅ **Intuitive**: Direct probability statements anyone can understand
- ✅ **Flexible**: No penalties for continuous monitoring
- ✅ **Complete**: Full uncertainty quantification
- ✅ **Actionable**: Naturally incorporates business context

---

## ⚡ Quick Start

### Prerequisites

- Python 3.10 or higher
- Poetry 2.0+ (for dependency management)
- Git

### Installation

```bash
# 1. Navigate to project directory
cd /home/zubair-ashfaque/GitHubProject/09-bayesian-ab-dashboard

# 2. Install dependencies
poetry install

# 3. Add Poetry to PATH (if needed)
export PATH="/home/zubair-ashfaque/.local/bin:$PATH"

# 4. Download Cookie Cats dataset
# Visit: https://www.kaggle.com/datasets/yufengsui/mobile-games-ab-testing
# Download cookie_cats.csv and place in data/raw/
```

### Run Examples

**Option 1: Simple Example (Synthetic Data)**
```bash
poetry run python examples/simple_ab_test.py
```

**Option 2: Real Data Analysis**
```bash
poetry run python examples/cookie_cats_analysis.py
```

**Option 3: Interactive Dashboard**
```bash
poetry run streamlit run streamlit_app/app.py
# Open http://localhost:8501 in your browser
```

### Verify Installation

```bash
# Run all 46 unit tests
poetry run pytest tests/unit/ -v
# Expected: 46 passed in ~2 seconds
```

---

## 🎨 Dashboard Features

The Streamlit dashboard provides a complete interactive environment for Bayesian A/B testing with 4 comprehensive pages:

### 1. 📊 Data Explorer

**Purpose**: Upload, validate, and explore your A/B test data

**Features**:
- **Dataset Overview**: Quick statistics (total users, control/treatment split, retention rates)
- **Data Quality Checks**: Automated validation with detailed error reporting
- **Interactive Visualizations**:
  - Distribution of game rounds (histogram + box plots)
  - Retention rate comparison by variant
  - User engagement analysis with segmentation
  - Quality metrics (missing values, duplicates, data types)
- **Preprocessing Preview**: Test data pipeline before analysis

**Use Case**: Before running analysis, ensure data quality and explore patterns

---

### 2. 🎯 Bayesian Analysis

**Purpose**: Run complete Bayesian A/B tests with customizable parameters

**Sidebar Controls**:
- **Prior Selection**: Choose from 6 predefined priors or create custom
  - Uninformative (flat)
  - Weakly Informative
  - Informative (with configurable parameters)
  - Skeptical
  - Pessimistic
  - Optimistic
- **ROPE Configuration**: Define practical significance threshold (±0.1% to ±5%)
- **MCMC Parameters**:
  - Draws per chain: 500-4000
  - Number of chains: 2-8
  - Tuning steps: 500-2000
- **Decision Threshold**: 50%-99% probability cutoff

**Results Display** (4 Interactive Tabs):

1. **Posterior Distributions**
   - Overlapping distributions of control vs treatment
   - Mean and credible intervals visualized
   - Interpretation guidance

2. **Effect Size Analysis**
   - Distribution of difference (Treatment - Control)
   - ROPE region highlighted
   - Key probabilities: P(positive), P(in ROPE), P(negative)

3. **Summary Report**
   - Comprehensive visual report with all statistics
   - Posterior distributions + effect size + metrics table
   - Publication-ready figure

4. **Detailed Statistics**
   - Numerical tables for all parameters
   - Control group stats (mean, std, HDI)
   - Treatment group stats
   - Effect size metrics
   - Relative uplift percentages
   - Decision recommendation

**Use Case**: Run production Bayesian analysis with full control over parameters

---

### 3. 📚 Prior Library

**Purpose**: Explore, compare, and understand prior distributions

**Features**:

**Interactive Prior Comparison**:
- Select multiple priors to visualize side-by-side
- Overlapping density plots
- Comparison table with statistics (α, β, mean, std, mode, 95% CI)

**Custom Prior Builder**:
- Interactive sliders for α and β parameters
- Real-time statistics and visualization
- Learn by experimentation

**Educational Content**:
- Detailed description of each prior with:
  - Use cases and best practices
  - Characteristics and behavior
  - Effective sample size interpretation
  - When to use each prior
- Individual visualizations showing:
  - PDF with mean and mode marked
  - 95% credible interval shaded
  - Key statistics displayed

**6 Available Priors**:

1. **Uninformative** - Beta(1, 1)
   - Flat prior, all rates equally likely
   - Use when: No prior knowledge

2. **Weakly Informative** - Configurable (default μ=0.30)
   - Mild preference, n_eff=10
   - Use when: Default choice for most tests

3. **Informative** - Fully configurable
   - Strong prior with adjustable confidence
   - Use when: Historical data available

4. **Skeptical** - Configurable (default μ=0.40)
   - Assumes small effects, n_eff=40
   - Use when: Testing bold claims

5. **Pessimistic** - Configurable (default μ=0.20)
   - Expects low rates, n_eff=30
   - Use when: New product, conservative estimates

6. **Optimistic** - Configurable (default μ=0.60)
   - Expects high rates, n_eff=30
   - Use when: Established product

**Interactive Features**:
- Adjust α and β sliders to see effect on distribution
- Real-time calculation of mean, std, mode
- Visual feedback on prior shape

**Use Case**: Understand and select appropriate priors for your analysis

---

### 4. 📖 Learn Bayesian

**Purpose**: Educational content for understanding Bayesian A/B testing

**5 Comprehensive Tabs**:

#### Tab 1: Why Bayesian?

**Advantages Section**:
- Intuitive interpretation with examples
- No p-value confusion
- Incorporate prior knowledge
- Complete information (full posteriors)
- Flexible decision making
- Works with small samples

**Considerations Section**:
- Computational cost
- Prior selection responsibility
- Learning curve
- Software requirements

**Real-World Example**:
- Cookie Cats scenario walkthrough
- Frequentist vs Bayesian comparison
- Practical interpretation

#### Tab 2: Key Concepts

**6 Interactive Concept Modules**:

1. **Prior Distribution**
   - Interactive visualization
   - Adjustable α and β parameters
   - Mean and effective sample size calculation
   - Real-time feedback

2. **Likelihood**
   - Binomial distribution explanation
   - Code example
   - Interpretation guide

3. **Posterior Distribution**
   - Bayes' theorem explained
   - Beta-Binomial conjugacy
   - Interactive prior → posterior update demo
   - Adjust prior and data to see posterior change
   - Visual comparison of prior vs posterior

4. **HDI (Highest Density Interval)**
   - Bayesian credible intervals explained
   - Interactive credibility level slider
   - Visual HDI shading on distribution
   - Comparison to confidence intervals

5. **ROPE (Region of Practical Equivalence)**
   - Practical significance concept
   - Interactive ROPE width adjustment
   - Decision rules explained
   - Probability calculations visualized

6. **MCMC (Markov Chain Monte Carlo)**
   - NUTS sampler explanation
   - Key concepts: chains, draws, tuning
   - Convergence diagnostics (R̂, ESS)
   - Code example with PyMC

#### Tab 3: The Math

**Complete Mathematical Foundations**:
- Bayes' theorem with LaTeX equations
- Beta-Binomial conjugate model
- Effect size calculations
- Relative uplift formulas
- HDI definition
- ROPE decision rules
- All formulas rendered beautifully

#### Tab 4: Bayesian vs Frequentist

**Comprehensive Comparison Table**:
- Interpretation differences
- Null hypothesis testing
- P-values vs probabilities
- Confidence vs credible intervals
- Prior knowledge handling
- Stopping rules
- Multiple testing
- Small sample behavior
- Computational cost
- Learning curve

**When to Use Each**:
- Frequentist use cases
- Bayesian use cases
- Decision framework

#### Tab 5: Interpretation Guide

**Step-by-Step Interpretation**:

1. **Posterior Distributions**
   - How to read the plots
   - Width = uncertainty
   - Overlap = ambiguity

2. **Effect Size Distribution**
   - Mean = expected difference
   - Position relative to ROPE
   - Practical significance

3. **Probability Metrics**
   - P(B > A) interpretation
   - P(effect in ROPE) meaning
   - Decision thresholds

4. **HDI Interpretation**
   - Width = precision
   - Inclusion of zero
   - Practical use

5. **Decision Recommendations**
   - 4 possible outcomes explained
   - Action recommendations
   - Business implications

**Sample Report Template**:
- Complete A/B test report example
- All sections filled out
- Professional format

**Common Pitfalls**:
- Probability vs p-value confusion
- Ignoring practical significance
- Over-interpreting weak priors
- Inappropriate prior selection
- Stopping too early
- Not checking convergence

**Use Case**: Learn Bayesian concepts through interactive examples

---

## 📸 Dashboard Screenshots

The following screenshots showcase the complete Bayesian A/B Testing Dashboard workflow, from initial data exploration through final analysis and decision making.

### Welcome Page

The landing page provides an overview of the complete Bayesian analysis workflow and highlights key advantages over traditional frequentist methods.

![Dashboard Home](images/dashboard_home.png)

*The homepage introduces users to the five-step workflow: Upload Data, Configure Analysis, Run Analysis, View Results, and Make Decisions. It emphasizes the intuitive interpretation of results with direct probability statements rather than confusing p-values.*

---

### Data Explorer Page

Before running any analysis, the Data Explorer page helps you understand your dataset through comprehensive visualizations and quality checks.

![Data Explorer Overview](images/data_explorer.png)

*Dataset overview showing 90,189 total users split between control (gate_30: 44,700 users) and treatment (gate_40: 45,489 users) groups. The interface displays sample data with columns for user ID, variant assignment, game rounds played, and retention metrics.*

#### Distribution Analysis Tab

The first tab provides deep insights into how game rounds are distributed across the entire dataset and by experimental variant.

![Distribution Analysis](images/exploratory_distribution_analysis.png)

*The Distribution Analysis tab reveals the distribution of game rounds with two complementary views. The left histogram shows that the overall distribution is heavily right-skewed with most users playing fewer than 10 rounds, while the right panel displays box plots comparing game rounds by variant. Summary statistics at the bottom reveal that gate_30 users averaged 52.46 rounds with a standard deviation of 256.72, while gate_40 users averaged 51.29 rounds with a standard deviation of 103.29. Both variants show similar median values (5 rounds) but gate_30 exhibits higher variability with a maximum of 49,854 rounds compared to gate_40's maximum of 2,640 rounds.*

#### Retention Comparison Tab

The second tab focuses specifically on retention metrics, comparing both 1-day and 7-day retention rates between experimental groups.

![Retention Comparison](images/exploratory_retention_comparison.png)

*The Retention Comparison tab presents side-by-side bar charts showing retention rates for both variants. For gate_30, the 1-day retention is 44.82% and 7-day retention is 19.02% (based on 44,700 users). For gate_40, the 1-day retention is 44.23% and 7-day retention is 18.20% (based on 45,489 users). The visual comparison makes it immediately clear that while both variants have similar 1-day retention, the control group (gate_30) maintains a slightly higher 7-day retention rate, which is the primary metric of interest for the A/B test.*

#### Engagement Analysis Tab

The third tab segments users by engagement level to understand how player behavior relates to retention outcomes.

![Engagement Analysis](images/exploratory_engagement_analysis.png)

*The Engagement Analysis tab categorizes users into four engagement levels based on game rounds played: Low (0-20 rounds), Medium (20-50 rounds), Very High (100+ rounds), and High (50-100 rounds). The pie chart on the left shows that 53.1% of users fall into the Low engagement category, 20.4% are Medium, 12.1% are High, and 14.4% are Very High. The bar chart on the right reveals a critical insight: 7-day retention increases dramatically with engagement level, rising from around 10% for Low engagement users to approximately 90% for Very High engagement users. This strong positive correlation suggests that strategies to increase early engagement could substantially improve long-term retention.*

#### Data Quality Tab

The fourth tab performs comprehensive data validation to ensure the dataset is clean and ready for statistical analysis.

![Data Quality](images/exploratory_data_quality.png)

*The Data Quality Check tab confirms that the dataset passes all validation requirements with a green success message: "Data validation passed - no issues found!" The dashboard shows zero missing values, zero duplicate user IDs, and confirms all data types are valid. This rigorous quality check provides confidence that the subsequent Bayesian analysis will be based on clean, reliable data. The expandable "Column Information" section allows users to examine detailed metadata about each variable in the dataset.*

---

### Bayesian Analysis Page

The core analysis page provides complete control over prior selection, MCMC parameters, and decision thresholds.

![Bayesian Analysis Configuration](images/bayesian_analysis.png)

*Analysis configuration interface showing the Cookie Cats experiment results: Control group (35,760 users, 19.24% retention) vs Treatment group (36,391 users, 18.29% retention). The sidebar allows selection of prior distributions, ROPE bounds, MCMC sampling parameters, and decision thresholds.*

![Prior Selection Options](images/prior_selection_6.png)
*The Prior Type dropdown menu offers six carefully crafted prior distributions: Uninformative (Flat), Weakly Informative, Mobile Game Default, Informative, Skeptical, Pessimistic, and Optimistic. Each prior encodes different levels of prior knowledge and assumptions about expected retention rates.*

![Posterior Distributions](images/posterior_distributions.png)
![Posterior Distributions](images/posterior_distributions_2.png)

*Posterior distribution plots for control and treatment groups show overlapping probability distributions. The control group (p_control) has a mean of 0.19 (19% retention) while the treatment group (p_treatment) has a mean of 0.18 (18% retention). The 95% Highest Density Interval (HDI) provides the range of plausible values for each group's true retention rate.*

### Effect Size Analysis

Understanding the difference between groups is crucial for making informed decisions.

![Effect Size Distribution Full View](images/effect_size_full_view.png)

*The effect size distribution provides a complete picture of the difference between treatment and control groups. The distribution is centered at a mean of negative 0.0095 (shown by the solid green vertical line), indicating the treatment group has slightly lower retention. The 95% HDI ranges from negative 0.0152 to negative 0.0036, displayed at the top of the chart. The shaded light blue region represents the ROPE (Region of Practical Equivalence), which captures differences considered too small to matter practically. A critical insight emerges from the statistics displayed: only 0.04% of the distribution falls above zero (meaning treatment is better than control), while a full 57% of the distribution falls within the ROPE. The red dashed vertical line at zero represents no effect. This visualization elegantly combines the direction of effect (negative), magnitude (small), statistical confidence (95% HDI), and practical significance (ROPE), giving decision-makers all the information they need in a single, interpretable chart.*

---

### Results Summary

The comprehensive summary report combines all key visualizations and statistics in a publication-ready format.

![Complete Summary Report](images/summary_report_complete.png)

*The Bayesian A/B Test Summary Report presents a holistic view that synthesizes all analysis results into one comprehensive visualization. The top panel displays the posterior distributions for both control (blue) and treatment (red) groups with dashed vertical lines marking the observed retention rates at 19.24% and 18.29% respectively. The solid colored histograms represent our updated beliefs after incorporating the data with our prior knowledge. The bottom-left panel shows the effect size distribution as a green histogram centered at negative 0.0095, with the red dashed line at zero clearly visible to the right of most of the distribution mass. The bottom-right panel contains a fascinating probability plot showing a horizontal line at approximately 0.04, representing the vanishingly small probability that treatment performs better than control. The comprehensive metrics table at the bottom provides exact numbers: control has an observed rate of 0.1924 and posterior mean of 0.1926 with 95% HDI of [0.1884, 0.1966], while treatment shows observed rate of 0.1829 and posterior mean of 0.1831 with 95% HDI of [0.1791, 0.1872]. The difference column confirms the mean effect of negative 0.0095 with credible interval [negative 0.0152, negative 0.0036].*

### Detailed Statistics and Decision Recommendation

Beyond visualizations, the dashboard provides comprehensive numerical statistics and actionable business recommendations.

![Detailed Statistics Full View](images/detailed_statistics_full.png)

*The Detailed Statistics tab organizes all numerical results in a clear, scannable table format. For the control group (gate_30), the posterior mean is 0.1926 with a standard deviation of 0.0021, and the 95% HDI spans from 0.1884 to 0.1966. The treatment group (gate_40) shows a posterior mean of 0.1831 with standard deviation of 0.0021 and 95% HDI of [0.1791, 0.1872]. The Effect Size section reveals a mean difference of negative 0.0095 with standard deviation of 0.0029 and 95% HDI ranging from negative 0.0152 to negative 0.0036. The Relative Uplift section translates these absolute differences into percentage terms, showing a mean relative change of negative 4.91% with 95% HDI spanning from negative 7.77% to negative 1.90%. These statistics provide stakeholders with precise numerical values for presentations, reports, and decision-making documentation.*

![Decision and Prior Information](images/decision_recommendation.png)

*The Decision section delivers the actionable bottom line: "CONTROL BETTER" with a clear recommendation stating "Control is better with 100.0% probability. Expected drop: negative 0.95%". This removes all ambiguity and translates complex statistical analysis into straightforward business guidance. The Prior Used section maintains complete transparency by documenting exactly which prior distribution informed the analysis: a Skeptical prior with parameters μ equals 0.48, alpha equals 16.0, beta equals 24.0, mean equals 0.400, and standard deviation equals 0.077. This documentation ensures reproducibility and allows other analysts to understand and critique the assumptions underlying the analysis. The yellow tip at the bottom encourages experimentation: "Try different priors and see how they affect the results. Bayesian analysis naturally incorporates prior beliefs!" This educational element reminds users that one of Bayesian methods' greatest strengths is the ability to formally incorporate domain knowledge through prior selection.*

**Key Insights from Analysis:**

The Bayesian analysis of the Cookie Cats experiment reveals a nuanced story that goes beyond simple "statistically significant" or "not significant" labels. The posterior distributions show that while there is overlap between the control and treatment groups, the data provides strong evidence that the control group (gate at level 30) performs better than the treatment group (gate at level 40) in terms of 7-day retention.

The effect size analysis is particularly illuminating. With a mean difference of negative 0.95 percentage points and a 95% HDI that ranges entirely below zero (from negative 1.52 to negative 0.36 percentage points), we can be highly confident that moving the gate from level 30 to level 40 actually decreases player retention. The probability that treatment is better than control is vanishingly small at just 0.04%, which translates to overwhelming evidence favoring the control variant.

However, the practical significance is where the analysis becomes truly interesting. A full 57% of the effect size distribution falls within the ROPE (Region of Practical Equivalence), suggesting that while the difference is real, it may not be large enough to warrant immediate action. This is the beauty of Bayesian analysis: rather than forcing a binary decision, it provides the full probability distribution that captures both the direction and magnitude of effects, along with our uncertainty about them.

The decision recommendation is clear: "CONTROL BETTER" with 100.0% probability. This means that based on the data and our prior beliefs, we should maintain the gate at level 30 rather than moving it to level 40. The expected negative impact of negative 0.95 percentage points may seem small, but at scale with millions of players, this translates to thousands of additional retained players by keeping the gate at the earlier level.

This analysis demonstrates the power of Bayesian methods to provide actionable insights while acknowledging uncertainty. Rather than simply declaring results "significant" or "not significant," we can make informed business decisions based on probabilities, effect sizes, and practical considerations. The complete posterior distributions enable stakeholders to assess the risk and potential impact of different decisions, leading to more nuanced and effective product strategies.

---

## 🏗️ Architecture

### Project Structure

```
09-bayesian-ab-dashboard/
│
├── src/                          # Core Python package (all business logic)
│   ├── data/                     # Data pipeline
│   │   ├── loader.py            # CSV loading with error handling
│   │   ├── validator.py         # Pydantic schema validation
│   │   └── preprocessor.py      # Cleaning, feature engineering, splitting
│   │
│   ├── models/                   # Bayesian modeling
│   │   ├── ab_test.py           # Core BayesianABTest class (PyMC model)
│   │   ├── priors.py            # PriorLibrary with 6 predefined priors
│   │   └── metrics.py           # Convergence diagnostics, credible intervals
│   │
│   ├── visualization/            # Plotting functions
│   │   └── plots.py             # ArviZ + Matplotlib + Plotly visualizations
│   │
│   └── utils/                    # Utilities
│       ├── config.py            # Configuration management
│       └── logging.py           # Structured logging
│
├── streamlit_app/                # Multi-page Streamlit dashboard
│   ├── app.py                   # Main homepage
│   └── pages/                   # Dashboard pages (auto-discovered)
│       ├── 1_📊_Data_Explorer.py
│       ├── 2_🎯_Bayesian_Analysis.py
│       ├── 3_📚_Prior_Library.py
│       └── 4_📖_Learn_Bayesian.py
│
├── examples/                     # Runnable example scripts
│   ├── simple_ab_test.py        # Quick demo with synthetic data
│   └── cookie_cats_analysis.py  # Full analysis on real data
│
├── tests/                        # Test suite (46 tests)
│   ├── conftest.py              # Pytest fixtures
│   └── unit/                    # Unit tests
│       ├── test_data_loader.py
│       ├── test_data_validator.py
│       ├── test_data_preprocessor.py
│       └── test_models_priors.py
│
├── conf/                         # Hydra configuration files
│   ├── config.yaml              # Main config
│   ├── data/                    # Data configs
│   ├── model/                   # Model configs
│   └── streamlit/               # Dashboard configs
│
├── data/                         # Data directory (DVC tracked)
│   ├── raw/                     # Original data (cookie_cats.csv)
│   ├── processed/               # Preprocessed data
│   └── external/                # External datasets
│
├── .streamlit/                   # Streamlit configuration
│   └── config.toml              # Theme, server settings
│
├── pyproject.toml                # Poetry dependencies (257 packages)
├── poetry.lock                   # Locked dependency versions
├── .gitignore                    # Git ignore rules
├── .dvcignore                    # DVC ignore rules
│
├── README.md                     # This file
├── QUICKSTART.md                 # 3-command quick start
├── DEMO_GUIDE.md                 # Complete demonstration guide
├── CONTRIBUTING.md               # Development guidelines
└── PROJECT_PLAN.md               # 11-phase implementation plan
```

### Data Flow

```
Raw Data (cookie_cats.csv)
    ↓
[CookieCatsDataLoader] ────→ pandas DataFrame
    ↓
[CookieCatsValidator] ─────→ Validation report
    ↓
[CookieCatsPreprocessor] ──→ Cleaned + engineered features
    ↓                          (train/test split)
[BayesianABTest]
    ├── Build PyMC model (Beta-Binomial)
    ├── Run MCMC (NUTS sampler)
    └── Generate trace (posterior samples)
        ↓
[Metrics & Diagnostics]
    ├── Posterior summary (mean, HDI)
    ├── Convergence (R̂, ESS)
    └── Decision (using ROPE)
        ↓
[Visualization]
    ├── Posterior distributions
    ├── Effect size plots
    └── Summary reports
        ↓
[Streamlit Dashboard] ─────→ Interactive UI
```

---

## 🔑 Key Concepts Explained

### 1. Bayesian Inference

**What it is**: A statistical approach that updates beliefs (prior) with evidence (data) to produce new beliefs (posterior).

**Formula**:
```
Posterior ∝ Likelihood × Prior
P(θ|data) ∝ P(data|θ) × P(θ)
```

**In A/B Testing**:
- **θ**: Conversion rate for each variant (p_A, p_B)
- **Prior**: What we believe about rates before the experiment
- **Likelihood**: How probable the observed data is
- **Posterior**: Updated belief after seeing data

**Example**:
- Prior belief: "Conversion rate is probably around 30%"
- See data: 120 conversions out of 1000 trials
- Posterior: "Conversion rate is now estimated at 12% (with uncertainty)"

---

### 2. Beta-Binomial Model

**Why this model?**
- **Beta distribution**: Perfect for modeling probabilities (0-1 range)
- **Binomial likelihood**: Models success/failure trials
- **Conjugate**: Beta prior + Binomial likelihood = Beta posterior (mathematically elegant!)

**Model Specification**:

```python
# Prior
p_control ~ Beta(α, β)
p_treatment ~ Beta(α, β)

# Likelihood
y_control ~ Binomial(n_control, p_control)
y_treatment ~ Binomial(n_treatment, p_treatment)

# Derived quantities
delta = p_treatment - p_control
relative_uplift = (p_treatment - p_control) / p_control
prob_b_better = P(p_treatment > p_control)
```

**Conjugacy Benefit**:
```
Prior: Beta(α, β)
+ Data: k successes in n trials
→ Posterior: Beta(α + k, β + n - k)
```

---

### 3. Prior Distributions

**What is a prior?**
Your belief about parameters before seeing data. Expressed as a probability distribution.

**How to choose**:

| Scenario | Prior Choice | Rationale |
|----------|--------------|-----------|
| No prior knowledge | Uninformative | Let data speak |
| Weak domain knowledge | Weakly Informative | Mild regularization |
| Historical data available | Informative | Leverage past experiments |
| Testing bold claims | Skeptical | Require strong evidence |
| New product launch | Pessimistic | Conservative estimates |
| Established product | Optimistic | Expect good performance |

**Prior Parameters**:
- **α (alpha)**: "Prior successes" or "pseudo-successes"
- **β (beta)**: "Prior failures" or "pseudo-failures"
- **α + β**: Effective sample size (strength of belief)
- **Mean**: α / (α + β)

**Example**:
- Prior: Beta(9, 41) means:
  - You've "seen" 9 successes and 41 failures (50 trials total)
  - Mean = 9/50 = 18%
  - Moderate confidence (equivalent to 50 observations)

---

### 4. MCMC (Markov Chain Monte Carlo)

**What it is**: Algorithm to sample from complex posterior distributions.

**Why needed?**
- Most posterior distributions don't have closed-form solutions
- Can't calculate P(θ|data) directly
- MCMC generates samples that approximate the posterior

**NUTS Sampler** (No-U-Turn Sampler):
- Advanced MCMC algorithm used by PyMC
- Self-tuning and efficient
- Explores parameter space intelligently

**Key Parameters**:

| Parameter | Meaning | Typical Value |
|-----------|---------|---------------|
| **draws** | Samples to keep per chain | 2000 |
| **tune** | Warmup samples (discarded) | 1000 |
| **chains** | Independent MCMC runs | 4 |
| **Total samples** | draws × chains | 8000 |

**Convergence Diagnostics**:
- **R̂ (R-hat)**: Should be < 1.01 (measures chain agreement)
- **ESS (Effective Sample Size)**: Should be > 400 (measures sampling efficiency)

**Example**:
```python
trace = model.fit(
    draws=2000,    # 2000 samples per chain
    tune=1000,     # 1000 warmup samples
    chains=4,      # 4 independent chains
    # Result: 8000 posterior samples
)
```

---

### 5. HDI (Highest Density Interval)

**What it is**: Bayesian credible interval containing specified probability mass.

**95% HDI means**:
- 95% probability the true value is in this interval
- Shortest interval containing 95% of posterior
- **NOT** the same as frequentist confidence interval!

**Interpretation**:
```
95% HDI: [0.15, 0.21]
→ "There's a 95% probability the true
   conversion rate is between 15% and 21%"
```

**Contrast with Confidence Interval**:
- **CI**: "If we repeated this experiment 100 times, 95 of the CIs would contain the true value"
- **HDI**: "Given this data, there's 95% probability the parameter is in this range"

**Width Interpretation**:
- Narrow HDI: Precise estimate (lots of data or strong prior)
- Wide HDI: Uncertain estimate (little data or weak prior)

---

### 6. ROPE (Region of Practical Equivalence)

**What it is**: Range of effect sizes considered "practically zero" for business decisions.

**Why needed?**
- Statistical significance ≠ practical significance
- A 0.1% improvement might be "statistically significant" but meaningless
- ROPE bridges statistics and business impact

**How to set ROPE**:
```python
# Example: ±1 percentage point
rope_lower = -0.01
rope_upper = 0.01

# Anything between -1% and +1% is "too small to care about"
```

**Decision Rules**:

| Condition | Decision | Action |
|-----------|----------|--------|
| P(effect > ROPE) > 95% | Treatment Better | Deploy treatment |
| P(effect < -ROPE) > 95% | Control Better | Keep control |
| P(effect in ROPE) > 95% | Practically Equal | Choose by other factors |
| None of above | Inconclusive | Collect more data |

**Example**:
```
Effect size distribution: Mean = 0.02 (2%)
ROPE: [-0.01, 0.01]

P(effect > 0.01) = 92%  → Strong evidence B is better
P(effect in ROPE) = 5%  → Very unlikely they're equal
P(effect < -0.01) = 3%  → Very unlikely A is better

Decision: Treatment is better (with 92% confidence)
```

---

### 7. Effect Size

**What it is**: The difference between variants.

**Absolute Effect**:
```
δ = p_treatment - p_control
```
Example: 0.12 - 0.10 = 0.02 (2 percentage points)

**Relative Uplift**:
```
Relative = (p_treatment - p_control) / p_control × 100%
```
Example: (0.12 - 0.10) / 0.10 = 20% improvement

**Why both matter**:
- **Absolute**: Practical business impact (revenue, users)
- **Relative**: Marketing and communication (20% better!)

**Full Distribution**:
Bayesian analysis gives entire distribution of effect size:
- Mean: Expected effect
- HDI: Uncertainty range
- P(positive): Probability of any improvement
- P(> threshold): Probability of meaningful improvement

---

### 8. Convergence Diagnostics

**Why important**: Ensure MCMC sampling worked correctly.

**Key Metrics**:

**R̂ (R-hat) - Gelman-Rubin statistic**:
- Measures agreement between chains
- Value: Should be very close to 1.0
- Threshold: R̂ < 1.01 for convergence
- Interpretation:
  - R̂ = 1.00: Perfect convergence
  - R̂ = 1.05: Chains haven't converged
  - R̂ > 1.1: Serious problems

**ESS (Effective Sample Size)**:
- Number of independent samples
- Always less than total samples
- Threshold: ESS > 400 (minimum)
- Higher is better: ESS > 1000 is great

**What to do if convergence fails**:
1. Increase tuning steps (tune=2000)
2. Increase draws (draws=4000)
3. Add more chains (chains=8)
4. Check for model misspecification

---

### 9. Posterior Predictive Checks

**What it is**: Generate synthetic data from posterior to validate model.

**Process**:
1. Sample parameters from posterior
2. Generate new data using those parameters
3. Compare synthetic data to observed data
4. If similar → model is good

**What to check**:
- Distribution shapes match
- Summary statistics similar
- No systematic deviations

**In this project**:
- Check if synthetic retention rates match observed
- Verify conversion distributions
- Validate sample size calculations

---

## 🛠️ Technology Stack

### Core Dependencies

| Category | Technology | Version | Purpose |
|----------|-----------|---------|---------|
| **Bayesian** | PyMC | 5.25.1 | MCMC inference, model building |
| **Bayesian** | ArviZ | 0.20.0 | Posterior analysis, diagnostics, plots |
| **Dashboard** | Streamlit | 1.50.0 | Interactive web application |
| **Data** | Pandas | 2.2.0 | Data manipulation |
| **Data** | NumPy | 1.26.0 | Numerical computing |
| **ML** | Scikit-learn | 1.7.2 | Train/test splitting, preprocessing |
| **Viz** | Matplotlib | 3.9.0 | Static plots |
| **Viz** | Plotly | 5.18.0 | Interactive visualizations |
| **Config** | Hydra | 1.3.2 | Configuration management |
| **Validation** | Pydantic | 2.5.0 | Data validation |
| **Testing** | Pytest | 7.4.3 | Unit testing |
| **Quality** | Black | 23.12.0 | Code formatting |
| **Quality** | MyPy | 1.7.1 | Type checking |
| **Quality** | Flake8 | 6.1.0 | Linting |
| **Version** | DVC | 3.45.0 | Data version control |
| **Package** | Poetry | 2.2.1 | Dependency management |

**Total**: 257 packages installed

### Why These Technologies?

**PyMC**:
- Industry standard for Bayesian modeling
- NUTS sampler (state-of-the-art MCMC)
- Excellent documentation
- Active community

**ArviZ**:
- Purpose-built for Bayesian analysis
- Beautiful, informative plots
- Convergence diagnostics
- Compatible with PyMC

**Streamlit**:
- Rapid dashboard development
- Pure Python (no HTML/CSS/JS)
- Automatic reactivity
- Easy deployment

**Poetry**:
- Modern dependency management
- Reproducible environments
- Lock file for exact versions
- Better than pip + requirements.txt

**Hydra**:
- Flexible configuration
- Override from command line
- Multiple config compositions
- Experiment tracking

---

## 🧪 Development

### Running Tests

```bash
# All tests (46 total)
poetry run pytest

# With coverage report
poetry run pytest --cov=src --cov-report=html
# Open htmlcov/index.html to view coverage

# Specific test file
poetry run pytest tests/unit/test_data_loader.py -v

# With detailed output
poetry run pytest -vv
```

**Test Coverage**:
- Data loading: 6 tests
- Data validation: 9 tests
- Preprocessing: 11 tests
- Prior distributions: 20 tests
- **Total**: 46 tests, 100% passing

### Code Quality

```bash
# Format code
poetry run black src/ tests/
poetry run isort src/ tests/

# Type checking
poetry run mypy src/

# Linting
poetry run flake8 src/ tests/
```

### Adding New Priors

1. Add method to `PriorLibrary` class:
```python
@staticmethod
def my_custom_prior(param1: float = 0.5) -> BetaPrior:
    """Description of prior."""
    n_effective = 20
    alpha = param1 * n_effective
    beta = (1 - param1) * n_effective
    return BetaPrior(alpha=alpha, beta=beta, name="Custom")
```

2. Update `list_all()` method to include it

3. Add description to Prior Library dashboard page

4. Write tests in `tests/unit/test_models_priors.py`

### Adding Dashboard Pages

Streamlit auto-discovers pages in `streamlit_app/pages/`:

1. Create file: `streamlit_app/pages/5_🆕_My_Page.py`
2. Add page content using Streamlit components
3. Page appears automatically in sidebar navigation

**Naming convention**: `{number}_{emoji}_{Name}.py`

---

## 📚 Documentation

### Available Guides

- **QUICKSTART.md**: 3-command quick start
- **DEMO_GUIDE.md**: Complete demonstration (5-15 min)
- **CONTRIBUTING.md**: Development workflow
- **PROJECT_PLAN.md**: 11-phase implementation roadmap

### Example Usage

**Load and Validate Data**:
```python
from data.loader import load_cookie_cats_data
from data.validator import CookieCatsValidator

df = load_cookie_cats_data()
validator = CookieCatsValidator()
is_valid, errors = validator.validate(df)
```

**Run Bayesian Analysis**:
```python
from models.ab_test import BayesianABTest
from models.priors import PriorLibrary

# Get prior
prior = PriorLibrary.weakly_informative(expected_rate=0.18)

# Build and fit model
model = BayesianABTest(
    prior_alpha=prior.alpha,
    prior_beta=prior.beta,
    rope_lower=-0.01,
    rope_upper=0.01
)

trace = model.fit(
    n_control=1000,
    y_control=180,
    n_treatment=1000,
    y_treatment=200,
    draws=2000,
    tune=1000,
    chains=4
)

# Get results
summary = model.get_posterior_summary()
decision = model.get_decision(threshold=0.95)
```

**Create Visualizations**:
```python
from visualization.plots import (
    plot_posterior_distributions,
    plot_effect_size_distribution,
    create_summary_report_figure
)

fig1 = plot_posterior_distributions(trace)
fig2 = plot_effect_size_distribution(trace)
fig3 = create_summary_report_figure(trace, control_data, treatment_data)
```

### API Reference

Full API documentation available in docstrings. Build with Sphinx:

```bash
poetry run sphinx-build -b html docs/ docs/_build/
```

---

## 📈 Project Status

**Current Phase**: ✅ **MVP Complete**

### Completed Features

✅ Data pipeline (loading, validation, preprocessing)
✅ Bayesian model (Beta-Binomial with PyMC)
✅ 6 predefined prior distributions
✅ MCMC inference with NUTS sampler
✅ Convergence diagnostics (R̂, ESS)
✅ Comprehensive visualizations
✅ 4-page interactive Streamlit dashboard
✅ 46 unit tests (all passing)
✅ Example scripts
✅ Complete documentation

### Roadmap

See [PROJECT_PLAN.md](PROJECT_PLAN.md) for the 11-phase implementation plan.

**Upcoming**:
- Phase 4: Additional visualizations (trace plots, forest plots)
- Phase 5: Multi-page dashboard enhancements
- Phase 6: FastAPI backend
- Phase 7: Integration tests
- Phase 8: Documentation (Sphinx)
- Phase 9: CI/CD pipeline
- Phase 10: Docker containerization
- Phase 11: Cloud deployment

---

## 🎓 Learning Objectives

This project demonstrates proficiency in:

1. ✅ **Bayesian Statistics**: Beta-Binomial models, MCMC, posterior inference
2. ✅ **PyMC Framework**: Model building, sampling, diagnostics
3. ✅ **Data Engineering**: ETL pipelines, validation, preprocessing
4. ✅ **Dashboard Development**: Streamlit multi-page apps
5. ✅ **Software Engineering**: Clean architecture, testing, documentation
6. ✅ **MLOps**: Poetry, DVC, configuration management
7. ✅ **Visualization**: ArviZ, Matplotlib, Plotly for statistical graphics

---

## 🤝 Contributing

Contributions welcome! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for:
- Development setup
- Code style guidelines
- Testing requirements
- Pull request process

---

## 📝 License

This project is for educational and portfolio purposes.

---

## 👤 Author

**Zubair Ashfaque**

- Portfolio: [zubairashfaque.github.io](https://zubairashfaque.github.io)
- GitHub: [@zubairashfaque](https://github.com/zubairashfaque)
- LinkedIn: [linkedin.com/in/zubairashfaque](https://linkedin.com/in/zubairashfaque)

---

## 🙏 Acknowledgments

- **Dataset**: Cookie Cats dataset by [Yufeng Sui on Kaggle](https://www.kaggle.com/datasets/yufengsui/mobile-games-ab-testing)
- **Inspiration**: [Bayesian Methods for Hackers](https://github.com/CamDavidsonPilon/Probabilistic-Programming-and-Bayesian-Methods-for-Hackers) by Cameron Davidson-Pilon

---

## 🔗 References

### Documentation
- [PyMC Documentation](https://www.pymc.io/)
- [ArviZ Documentation](https://python.arviz.org/)
- [Streamlit Documentation](https://docs.streamlit.io/)

### Learning Resources
- [Statistical Rethinking](https://xcelab.net/rm/statistical-rethinking/) by Richard McElreath
- [Bayesian Data Analysis](http://www.stat.columbia.edu/~gelman/book/) by Gelman et al.
- [PyMC Examples Gallery](https://www.pymc.io/projects/examples/en/latest/gallery.html)

### Dataset
- [Cookie Cats on Kaggle](https://www.kaggle.com/datasets/yufengsui/mobile-games-ab-testing)

---

## 📞 Support

For questions or issues:
1. Check [DEMO_GUIDE.md](DEMO_GUIDE.md) for troubleshooting
2. Review [PROJECT_PLAN.md](PROJECT_PLAN.md) for implementation details
3. Open an issue on GitHub
4. Contact the author

---

**⭐ If you find this project useful, please give it a star!**