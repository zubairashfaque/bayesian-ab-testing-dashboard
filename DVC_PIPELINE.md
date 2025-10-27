# DVC Pipeline Documentation

## Overview

This project uses DVC (Data Version Control) to create a reproducible data processing pipeline with three stages:

1. **Load Data** - Load raw Cookie Cats dataset
2. **Validate Data** - Perform quality checks and validation
3. **Preprocess Data** - Create features and train/test splits

## Pipeline Architecture

```
data/raw/cookie_cats.csv
         ↓
    [load_data]
         ↓
data/intermediate/loaded_data.csv
         ↓
   [validate_data]
         ↓
data/intermediate/validated_data.csv
         ↓
  [preprocess_data]
         ↓
data/processed/{processed_data.csv, train_data.csv, test_data.csv}
```

## Pipeline Stages

### Stage 1: Load Data
**Script**: `scripts/load_data.py`

**Purpose**: Load the Cookie Cats dataset from raw storage

**Dependencies**:
- `data/raw/cookie_cats.csv` (raw data file)
- `src/data/loader.py` (data loading module)

**Outputs**:
- `data/intermediate/loaded_data.csv` (loaded dataset)

**What it does**:
- Loads 90,189 records from Cookie Cats dataset
- Validates file existence and format
- Reports memory usage and column information
- Saves to intermediate storage for next stage

### Stage 2: Validate Data
**Script**: `scripts/validate_data.py`

**Purpose**: Validate data quality and integrity

**Dependencies**:
- `data/intermediate/loaded_data.csv` (from stage 1)
- `src/data/validator.py` (validation module)

**Outputs**:
- `data/intermediate/validated_data.csv` (validated dataset)
- `data/intermediate/validation_report.json` (validation report)

**What it does**:
- Checks for missing values
- Validates data types
- Detects duplicates
- Verifies column presence
- Validates value ranges (retention 0-1, game rounds >= 0)
- Creates comprehensive validation report
- Fails pipeline if validation errors found

**Validation Checks**:
- ✅ No missing values
- ✅ Correct data types (int64 for userid and sum_gamerounds, object for version, int64 for retention)
- ✅ No duplicate user IDs
- ✅ Valid version values (gate_30, gate_40)
- ✅ Valid retention values (0 or 1)
- ✅ Non-negative game rounds

### Stage 3: Preprocess Data
**Script**: `scripts/preprocess_data.py`

**Purpose**: Preprocess data and create train/test splits

**Dependencies**:
- `data/intermediate/validated_data.csv` (from stage 2)
- `src/data/preprocessor.py` (preprocessing module)

**Outputs**:
- `data/processed/processed_data.csv` (full processed dataset)
- `data/processed/train_data.csv` (training set - 80%)
- `data/processed/test_data.csv` (test set - 20%)
- `data/intermediate/preprocessing_report.json` (preprocessing report)

**What it does**:
- Creates engineered features (if applicable)
- Splits data into 80/20 train/test
- Maintains stratification by variant
- Computes split statistics
- Creates detailed preprocessing report

**Split Details**:
- **Random seed**: 42 (for reproducibility)
- **Test size**: 20%
- **Stratification**: By variant (gate_30/gate_40)

## Running the Pipeline

### Run Complete Pipeline
```bash
# Run all stages in order
poetry run dvc repro

# This will execute:
# 1. load_data
# 2. validate_data (if load_data succeeds)
# 3. preprocess_data (if validate_data succeeds)
```

### Run Specific Stage
```bash
# Run only load_data stage
poetry run dvc repro load_data

# Run only validate_data stage
poetry run dvc repro validate_data

# Run only preprocess_data stage
poetry run dvc repro preprocess_data
```

### Force Re-run (Ignore Cache)
```bash
# Force re-run all stages
poetry run dvc repro --force

# Force re-run specific stage
poetry run dvc repro --force load_data
```

### View Pipeline DAG
```bash
# Show pipeline structure
poetry run dvc dag

# Show ASCII visualization
poetry run dvc dag --ascii
```

### Check Pipeline Status
```bash
# Show what needs to be run
poetry run dvc status

# Show detailed status
poetry run dvc status -v
```

## Pipeline Files

### Configuration Files
- **`dvc.yaml`** - Pipeline stage definitions
- **`.dvc/`** - DVC metadata and cache
- **`.dvcignore`** - Files to ignore in DVC tracking

### Script Files
- **`scripts/load_data.py`** - Stage 1 script
- **`scripts/validate_data.py`** - Stage 2 script
- **`scripts/preprocess_data.py`** - Stage 3 script

### Data Directories
- **`data/raw/`** - Raw input data (tracked separately)
- **`data/intermediate/`** - Intermediate stage outputs (not committed)
- **`data/processed/`** - Final processed outputs (not committed)

## Output Reports

### Validation Report (`data/intermediate/validation_report.json`)
```json
{
  "is_valid": true,
  "errors": [],
  "record_count": 90189,
  "column_count": 5,
  "columns": ["userid", "version", "sum_gamerounds", "retention_1", "retention_7"],
  "dtypes": {...},
  "missing_values": {...},
  "duplicate_count": 0
}
```

### Preprocessing Report (`data/intermediate/preprocessing_report.json`)
```json
{
  "input_records": 90189,
  "output_records": 90189,
  "train_records": 72151,
  "test_records": 18038,
  "test_size_ratio": 0.2,
  "random_seed": 42,
  "splits": {
    "train": {"gate_30": 35760, "gate_40": 36391},
    "test": {"gate_30": 8940, "gate_40": 9098}
  },
  "retention_rates": {
    "train": {"1_day": 0.4473, "7_day": 0.1863},
    "test": {"1_day": 0.4518, "7_day": 0.1897}
  }
}
```

## Troubleshooting

### Pipeline Fails at Validation
```bash
# Check validation report
cat data/intermediate/validation_report.json

# Common issues:
# - Missing data in raw file
# - Incorrect column names
# - Invalid data types
# - Duplicate user IDs
```

### Pipeline Not Re-running
```bash
# Check if outputs are up-to-date
poetry run dvc status

# Force re-run if needed
poetry run dvc repro --force

# Clear cache and re-run
rm -rf .dvc/cache
poetry run dvc repro
```

### Dependencies Changed
```bash
# DVC automatically tracks dependencies
# If src files change, DVC will re-run affected stages

# Manual trigger
poetry run dvc repro
```

## Best Practices

1. **Always run full pipeline** after data changes:
   ```bash
   poetry run dvc repro
   ```

2. **Check validation report** before proceeding:
   ```bash
   cat data/intermediate/validation_report.json | jq '.is_valid'
   ```

3. **Version control**: Commit `dvc.yaml` and `.dvc/` files
   ```bash
   git add dvc.yaml .dvc/
   git commit -m "Update DVC pipeline"
   ```

4. **Don't commit data files**: `.gitignore` already excludes them
   - `data/intermediate/` - excluded
   - `data/processed/` - excluded

5. **Reproducibility**: Always use same random seed (42)

## Integration with Project

The DVC pipeline integrates with:

### Streamlit Dashboard
```python
# Dashboard automatically uses processed data
from data.loader import load_cookie_cats_data

df = load_cookie_cats_data()  # Loads from data/processed/
```

### Example Scripts
```python
# Examples use train/test splits
import pandas as pd

train_df = pd.read_csv("data/processed/train_data.csv")
test_df = pd.read_csv("data/processed/test_data.csv")
```

### Tests
```python
# Tests use processed data
def test_data_quality():
    df = pd.read_csv("data/processed/processed_data.csv")
    assert len(df) > 0
    assert "retention_7" in df.columns
```

## Next Steps

After pipeline completes successfully:

1. ✅ Verified data quality (Stage 2)
2. ✅ Created train/test splits (Stage 3)
3. ➡️ Run Bayesian analysis (see `examples/cookie_cats_analysis.py`)
4. ➡️ Launch dashboard (see `QUICKSTART.md`)
5. ➡️ Run tests (see `README.md`)

## Pipeline Commands Cheat Sheet

| Command | Description |
|---------|-------------|
| `dvc repro` | Run complete pipeline |
| `dvc repro <stage>` | Run specific stage |
| `dvc repro --force` | Force re-run all stages |
| `dvc dag` | Show pipeline graph |
| `dvc status` | Check what needs running |
| `dvc pull` | Download data from remote |
| `dvc push` | Upload data to remote |
| `dvc run` | Add new stage interactively |

---

**Note**: Ensure `data/raw/cookie_cats.csv` exists before running pipeline.
Download from: https://www.kaggle.com/datasets/yufengsui/mobile-games-ab-testing
