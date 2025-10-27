# 🚀 Demo Guide - Bayesian A/B Testing Dashboard

Complete step-by-step guide to run and demonstrate the project.

---

## 📋 Prerequisites

- Python 3.10+
- Poetry installed
- Git repository cloned

---

## 🎯 Quick Demo (5 minutes)

### Step 1: Navigate to Project

```bash
cd /home/zubair-ashfaque/GitHubProject/09-bayesian-ab-dashboard
```

### Step 2: Activate Poetry Environment

```bash
# Option A: Activate shell (recommended)
poetry shell

# Option B: Run commands with 'poetry run' prefix
# (use this if Step 2A doesn't work)
```

### Step 3: Verify Installation

```bash
# Check if packages are installed
poetry show | head -20

# Should show PyMC, ArviZ, Streamlit, etc.
```

### Step 4: Run Tests (Verify Everything Works)

```bash
# Run all tests
pytest tests/unit/ -v

# Expected output: 46 passed in ~2 seconds
```

### Step 5: Run Example Script (See Bayesian Analysis in Action)

```bash
# Run the simple example with synthetic data
python examples/simple_ab_test.py
```

**Expected Output:**
```
================================================================================
Bayesian A/B Test - Simple Example
================================================================================

1. Generating synthetic data...
   Control: 1000 samples, ~100 conversions
   Observed rate: 0.1000 (10.00%)

   Treatment: 1000 samples, ~120 conversions
   Observed rate: 0.1200 (12.00%)

2. Selecting prior distribution...
   Using: BetaPrior('Uninformative', alpha=1.0, beta=1.0, mean=0.500, std=0.289)

3. Building Bayesian model...
   Model built successfully

4. Running MCMC sampling (this may take a minute)...
   [Progress bar showing sampling...]
   MCMC sampling completed

5. Posterior Summary:
--------------------------------------------------------------------------------

Control Group:
  Mean: 0.1005
  95% HDI: [0.0820, 0.1203]

Treatment Group:
  Mean: 0.1207
  95% HDI: [0.1010, 0.1419]

Effect Size (Treatment - Control):
  Mean: 0.0202
  95% HDI: [0.0065, 0.0346]

Relative Uplift:
  Mean: 20.12%
  95% HDI: [6.47%, 34.43%]

Probability Treatment is Better:
  98.56%

6. Decision Analysis:
--------------------------------------------------------------------------------

Decision: TREATMENT_BETTER

Recommendation:
  Treatment is better with 98.56% probability. Expected uplift: 2.02%

7. Generating visualizations...
   ✓ Saved: examples/posterior_distributions.png
   ✓ Saved: examples/effect_size_distribution.png
   ✓ Saved: examples/summary_report.png

================================================================================
Analysis Complete!
================================================================================
```

### Step 6: Launch Streamlit Dashboard

```bash
# Start the dashboard
streamlit run streamlit_app/app.py
```

**Expected Output:**
```
  You can now view your Streamlit app in your browser.

  Local URL: http://localhost:8501
  Network URL: http://192.168.x.x:8501
```

### Step 7: View Dashboard in Browser

1. Open browser and go to: **http://localhost:8501**
2. You'll see the Bayesian A/B Testing Dashboard homepage
3. Navigate through the sidebar to explore features

---

## 📊 Full Demonstration (15 minutes)

### Demo 1: Run Analysis with Synthetic Data

```bash
# Activate environment
poetry shell

# Run example script
python examples/simple_ab_test.py

# View generated plots
ls -lh examples/*.png

# Display plot (if using GUI)
xdg-open examples/summary_report.png
# OR on Mac:
# open examples/summary_report.png
```

### Demo 2: Explore the Codebase

```bash
# View data loader
cat src/data/loader.py

# View Bayesian model
cat src/models/ab_test.py | head -50

# View available priors
cat src/models/priors.py | grep "def " | head -10

# View test coverage
pytest tests/unit/ --cov=src --cov-report=term-missing
```

### Demo 3: Interactive Python Session

```bash
# Start Python in Poetry environment
poetry run python

# Then run:
```

```python
# Import modules
import sys
from pathlib import Path
sys.path.insert(0, 'src')

import numpy as np
import pandas as pd
from models.ab_test import BayesianABTest
from models.priors import PriorLibrary

# Generate synthetic data
np.random.seed(42)
control = pd.Series(np.random.binomial(1, 0.10, 1000))
treatment = pd.Series(np.random.binomial(1, 0.12, 1000))

print(f"Control: {control.sum()}/{len(control)} = {control.mean():.2%}")
print(f"Treatment: {treatment.sum()}/{len(treatment)} = {treatment.mean():.2%}")

# Create model
model = BayesianABTest(prior_alpha=1.0, prior_beta=1.0)

# Fit model (this takes ~30 seconds)
print("\nFitting model...")
trace = model.fit(
    n_control=len(control),
    y_control=int(control.sum()),
    n_treatment=len(treatment),
    y_treatment=int(treatment.sum()),
    draws=1000,  # Fewer draws for speed
    tune=500,
    chains=2,
)

# Get decision
decision = model.get_decision(threshold=0.95)
print(f"\nDecision: {decision['decision']}")
print(f"Probability B > A: {decision['prob_b_better']:.2%}")
print(f"Recommendation: {decision['recommendation']}")

# Exit Python
exit()
```

### Demo 4: Test Different Priors

```bash
poetry run python
```

```python
import sys
sys.path.insert(0, 'src')
from models.priors import PriorLibrary

# List all available priors
priors = PriorLibrary.list_all()
for name, prior in priors.items():
    print(f"{name:20s} - {prior}")

# Get specific prior
informative = PriorLibrary.informative(expected_rate=0.40, confidence=0.8)
print(f"\nInformative prior: {informative.summary()}")

exit()
```

---

## 🎨 Streamlit Dashboard Demo

### Step 1: Start Dashboard

```bash
cd /home/zubair-ashfaque/GitHubProject/09-bayesian-ab-dashboard
poetry shell
streamlit run streamlit_app/app.py
```

### Step 2: Navigate the Dashboard

**Homepage Features:**
- ✅ Welcome message and project overview
- ✅ "Why Bayesian A/B Testing?" explanation
- ✅ Mathematical model specification
- ✅ Quick stats (6 priors, NUTS sampler, 10+ visualizations)
- ✅ Example code snippet
- ✅ Getting started guide

**Sidebar:**
- Project information
- Navigation (when more pages are added)
- Built with badges

### Step 3: Stop Dashboard

Press `Ctrl+C` in terminal to stop the Streamlit server.

---

## 📦 Working with Real Data (Cookie Cats)

### Option 1: Manual Download

1. Go to: https://www.kaggle.com/datasets/yufengsui/mobile-games-ab-testing
2. Download the dataset
3. Place `cookie_cats.csv` in `data/raw/`

```bash
# After downloading:
mv ~/Downloads/cookie_cats.csv data/raw/
ls -lh data/raw/cookie_cats.csv
```

### Option 2: Kaggle API (if configured)

```bash
# Install Kaggle CLI (already in dependencies)
poetry shell

# Download dataset
kaggle datasets download -d yufengsui/mobile-games-ab-testing
unzip mobile-games-ab-testing.zip -d data/raw/
ls -lh data/raw/cookie_cats.csv
```

### Step 3: Track with DVC

```bash
# Add dataset to DVC tracking
dvc add data/raw/cookie_cats.csv

# Commit DVC file to Git
git add data/raw/cookie_cats.csv.dvc data/raw/.gitignore
git commit -m "Add Cookie Cats dataset to DVC tracking"
```

### Step 4: Run Analysis on Real Data

Create a new script:

```bash
cat > examples/cookie_cats_analysis.py << 'EOF'
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from data.loader import load_cookie_cats_data
from data.validator import CookieCatsValidator
from data.preprocessor import CookieCatsPreprocessor
from models.ab_test import BayesianABTest

# Load data
print("Loading Cookie Cats data...")
df = load_cookie_cats_data()
print(f"Loaded {len(df)} rows")

# Validate
validator = CookieCatsValidator()
is_valid, errors = validator.validate(df)
if not is_valid:
    print("Validation errors:", errors)
    exit(1)
print("✓ Data validation passed")

# Preprocess
preprocessor = CookieCatsPreprocessor()
df_processed, train_df, test_df = preprocessor.preprocess(df)
print(f"✓ Preprocessed: {len(train_df)} train, {len(test_df)} test")

# Prepare data for analysis (7-day retention)
control_data = train_df[train_df['version'] == 'gate_30']['retention_7']
treatment_data = train_df[train_df['version'] == 'gate_40']['retention_7']

print(f"\nControl: {control_data.sum()}/{len(control_data)} = {control_data.mean():.2%}")
print(f"Treatment: {treatment_data.sum()}/{len(treatment_data)} = {treatment_data.mean():.2%}")

# Run Bayesian A/B test
print("\nRunning Bayesian A/B test...")
model = BayesianABTest(prior_alpha=1.0, prior_beta=1.0)
trace = model.fit(
    n_control=len(control_data),
    y_control=int(control_data.sum()),
    n_treatment=len(treatment_data),
    y_treatment=int(treatment_data.sum()),
    draws=2000,
    tune=1000,
    chains=4,
)

# Get decision
decision = model.get_decision(threshold=0.95)
print(f"\n{'='*60}")
print(f"DECISION: {decision['decision'].upper()}")
print(f"{'='*60}")
print(f"Probability B > A: {decision['prob_b_better']:.2%}")
print(f"Effect Size: {decision['delta_mean']:.4f}")
print(f"\n{decision['recommendation']}")
EOF

# Run the analysis
python examples/cookie_cats_analysis.py
```

---

## 🐛 Troubleshooting

### Issue 1: Poetry not found

```bash
# Install Poetry
curl -sSL https://install.python-poetry.org | python3 -
export PATH="/home/zubair-ashfaque/.local/bin:$PATH"
```

### Issue 2: Dependencies not installed

```bash
# Reinstall dependencies
cd /home/zubair-ashfaque/GitHubProject/09-bayesian-ab-dashboard
poetry install
```

### Issue 3: Tests failing

```bash
# Check Python version
python --version  # Should be 3.10+

# Reinstall and run tests
poetry install
poetry run pytest tests/unit/ -v
```

### Issue 4: Streamlit won't start

```bash
# Check if port 8501 is already in use
lsof -i :8501

# Use different port
streamlit run streamlit_app/app.py --server.port 8502
```

### Issue 5: Module not found errors

```bash
# Make sure you're in the right directory
pwd  # Should show: .../09-bayesian-ab-dashboard

# Activate Poetry environment
poetry shell
```

---

## 📝 Quick Reference Commands

```bash
# Activate environment
cd /home/zubair-ashfaque/GitHubProject/09-bayesian-ab-dashboard
poetry shell

# Run tests
pytest tests/unit/ -v

# Run example
python examples/simple_ab_test.py

# Start dashboard
streamlit run streamlit_app/app.py

# View logs
ls -lh examples/*.png

# Check Git status
git log --oneline
git status

# Exit environment
exit  # or Ctrl+D
```

---

## 🎬 Recording a Demo Video

### Script Outline:

1. **Introduction** (30 seconds)
   - Show project structure: `tree -L 2`
   - Explain tech stack

2. **Run Tests** (30 seconds)
   - `pytest tests/unit/ -v`
   - Show 46 tests passing

3. **Run Example** (2 minutes)
   - `python examples/simple_ab_test.py`
   - Show output and generated plots

4. **Launch Dashboard** (1 minute)
   - `streamlit run streamlit_app/app.py`
   - Navigate homepage

5. **Code Walkthrough** (1 minute)
   - Show key files: loader, model, priors
   - Highlight clean architecture

---

## ✅ Demonstration Checklist

- [ ] Navigate to project directory
- [ ] Activate Poetry environment
- [ ] Run tests (46 passing)
- [ ] Run simple example
- [ ] View generated plots
- [ ] Launch Streamlit dashboard
- [ ] Open in browser (localhost:8501)
- [ ] Show code structure
- [ ] Explain Bayesian approach
- [ ] Demo interactive analysis

---

**Ready to impress! 🚀**
