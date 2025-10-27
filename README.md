# Bayesian A/B Testing Dashboard

Production-grade Bayesian A/B testing dashboard analyzing the Cookie Cats mobile game experiment using PyMC, ArviZ, and Streamlit.

## 🎯 Project Overview

Mobile game company Tactile Entertainment conducted an A/B test to determine whether moving a forced wait time (gate) from level 30 to level 40 would improve player retention. This project provides a complete Bayesian analysis with an interactive dashboard for non-statisticians.

### Dataset: Cookie Cats Mobile Game A/B Test
- **Source**: [Kaggle Dataset](https://www.kaggle.com/datasets/yufengsui/mobile-games-ab-testing)
- **Size**: 90,189 players
- **Variants**:
  - Control (gate_30): 44,700 players
  - Treatment (gate_40): 45,489 players
- **Metrics**: 1-day retention, 7-day retention

### Why Bayesian?
- ✅ **Intuitive**: "94% probability B is better" vs confusing p-values
- ✅ **Flexible**: Can peek at results without multiple testing penalties
- ✅ **Complete**: Full posterior distribution, not just point estimates
- ✅ **Actionable**: Directly answers business questions

## 🏗️ Architecture

```
09-bayesian-ab-dashboard/
├── src/                    # Core Python package
│   ├── data/              # Data loading, validation, preprocessing
│   ├── models/            # Bayesian model (PyMC), inference, priors
│   ├── visualization/     # Plots (ArviZ, Matplotlib, Plotly)
│   ├── ui/                # Streamlit components
│   └── utils/             # Configuration, logging
├── streamlit_app/         # Multi-page dashboard
├── api/                   # FastAPI backend (optional)
├── tests/                 # Unit & integration tests
├── notebooks/             # Jupyter exploration
├── conf/                  # Hydra configurations
├── data/                  # Raw & processed data (DVC tracked)
├── models/                # Trained models (DVC tracked)
└── docs/                  # Sphinx documentation
```

## 🧮 Mathematical Model

### Beta-Binomial Model

**Priors**:
- p_A ~ Beta(α, β)
- p_B ~ Beta(α, β)

**Likelihood**:
- y_A ~ Binomial(n_A, p_A)
- y_B ~ Binomial(n_B, p_B)

**Derived Quantities**:
- δ = p_B - p_A (effect size)
- P(B better) = P(p_B > p_A)

**Prior Options**:
- Uninformative: α=1, β=1 (flat prior)
- Weakly Informative: α=5, β=10 (mild skepticism)
- Informative: α=10, β=15 (typical 40% retention)

## 🚀 Getting Started

### Prerequisites
- Python 3.10+
- Poetry (for dependency management)
- DVC (for data versioning)

### Installation

1. Clone the repository:
```bash
cd /home/zubair-ashfaque/GitHubProject/09-bayesian-ab-dashboard
```

2. Install dependencies with Poetry:
```bash
poetry install
```

3. Initialize DVC:
```bash
dvc init
```

4. Download the Cookie Cats dataset from Kaggle and place in `data/raw/`:
```bash
# Download from: https://www.kaggle.com/datasets/yufengsui/mobile-games-ab-testing
# Place cookie_cats.csv in data/raw/
```

### Running the Dashboard

```bash
poetry run streamlit run streamlit_app/app.py
```

The dashboard will be available at `http://localhost:8501`

## 📊 Dashboard Features

### 1. Setup Page
- Upload experiment data
- Configure prior distributions
- Set MCMC sampling parameters
- Define ROPE (Region of Practical Equivalence)

### 2. Analysis Page
- Run Bayesian inference
- Display posterior distributions
- Calculate P(B better than A)
- Show credible intervals

### 3. Results Page
- Interactive visualizations (ArviZ)
- Effect size analysis
- Decision recommendations
- Export results

### 4. Diagnostics Page
- Trace plots
- R-hat convergence diagnostics
- Effective sample size (ESS)
- Posterior predictive checks

## 🧪 Testing

Run the test suite:
```bash
poetry run pytest
```

With coverage:
```bash
poetry run pytest --cov=src --cov-report=html
```

## 📚 Technology Stack

- **Bayesian Inference**: PyMC 5.x
- **Visualization**: ArviZ, Matplotlib, Seaborn, Plotly
- **Dashboard**: Streamlit
- **Data Processing**: Pandas, NumPy
- **Configuration**: Hydra
- **Testing**: Pytest
- **Type Checking**: MyPy
- **Code Formatting**: Black, isort
- **Data Versioning**: DVC
- **Dependency Management**: Poetry

## 📈 Project Status

**Current Phase**: Phase 1 - Project Setup ⏳

See [PROJECT_PLAN.md](PROJECT_PLAN.md) for detailed implementation roadmap.

## 📖 Documentation

Full documentation available in `docs/` directory. Build with:
```bash
poetry run sphinx-build -b html docs/ docs/_build/
```

## 🎓 Learning Objectives

1. ✅ Implement Bayesian inference with PyMC
2. ✅ Build production-grade MLOps workflow
3. ✅ Create interactive dashboards with Streamlit
4. ✅ Master DVC for data versioning
5. ✅ Deploy live portfolio project

## 📝 License

This project is for educational and portfolio purposes.

## 👤 Author

**Zubair Ashfaque**
- Portfolio: [zubairashfaque.github.io](https://zubairashfaque.github.io)
- GitHub: [@zubairashfaque](https://github.com/zubairashfaque)

## 🔗 References

- [PyMC Documentation](https://www.pymc.io/)
- [ArviZ Documentation](https://python.arviz.org/)
- [Streamlit Documentation](https://docs.streamlit.io/)
- [Cookie Cats Dataset](https://www.kaggle.com/datasets/yufengsui/mobile-games-ab-testing)
- [Bayesian Methods for Hackers](https://github.com/CamDavidsonPilon/Probabilistic-Programming-and-Bayesian-Methods-for-Hackers)
