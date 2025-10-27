# ⚡ Quick Start - 3 Commands to Demo

## 🚀 Fastest Demo (30 seconds)

```bash
# 1. Navigate to project
cd /home/zubair-ashfaque/GitHubProject/09-bayesian-ab-dashboard

# 2. Activate environment
export PATH="/home/zubair-ashfaque/.local/bin:$PATH"
poetry shell

# 3. Run example
python examples/simple_ab_test.py
```

## 🎨 Launch Dashboard (1 minute)

```bash
cd /home/zubair-ashfaque/GitHubProject/09-bayesian-ab-dashboard
export PATH="/home/zubair-ashfaque/.local/bin:$PATH"
poetry shell
streamlit run streamlit_app/app.py
```

Then open: **http://localhost:8501**

## ✅ Verify Everything Works

```bash
cd /home/zubair-ashfaque/GitHubProject/09-bayesian-ab-dashboard
export PATH="/home/zubair-ashfaque/.local/bin:$PATH"
poetry shell
pytest tests/unit/ -v
# Expected: 46 passed
```

## 📚 More Details

See **DEMO_GUIDE.md** for complete demonstration steps.

## 🎨 What's in the Dashboard?

The Streamlit dashboard includes 4 interactive pages:

1. **📊 Data Explorer** - Upload, view, and explore the Cookie Cats dataset
   - Dataset statistics and quality checks
   - Interactive visualizations (distributions, retention rates, engagement)
   - Data preprocessing preview

2. **🎯 Bayesian Analysis** - Run full A/B tests with interactive controls
   - Select prior distributions (6 predefined + custom)
   - Configure ROPE and MCMC parameters
   - View posterior distributions, effect sizes, and decisions
   - Complete statistical summaries

3. **📚 Prior Library** - Explore and compare prior distributions
   - Visualize all 6 available priors
   - Create custom priors interactively
   - Compare multiple priors side-by-side
   - Learn when to use each prior

4. **📖 Learn Bayesian** - Educational content and interpretation guide
   - Why choose Bayesian A/B testing?
   - Key concepts explained (prior, likelihood, posterior, HDI, ROPE, MCMC)
   - Mathematical foundations
   - Bayesian vs Frequentist comparison
   - Step-by-step interpretation guide
