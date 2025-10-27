# Raw Data Directory

## Cookie Cats Dataset

### Download Instructions:

**Option 1: Using Kaggle API (Recommended)**

1. Get your Kaggle API credentials:
   - Go to https://www.kaggle.com/account
   - Scroll to "API" section
   - Click "Create New API Token"
   - Save `kaggle.json` to `~/.kaggle/kaggle.json`
   - Set permissions: `chmod 600 ~/.kaggle/kaggle.json`

2. Download dataset:
   ```bash
   cd /home/zubair-ashfaque/GitHubProject/09-bayesian-ab-dashboard
   poetry run kaggle datasets download -d yufengsui/mobile-games-ab-testing
   unzip mobile-games-ab-testing.zip -d data/raw/
   mv data/raw/cookie_cats.csv data/raw/cookie_cats.csv
   ```

**Option 2: Manual Download**

1. Visit: https://www.kaggle.com/datasets/yufengsui/mobile-games-ab-testing
2. Click "Download" button
3. Extract and place `cookie_cats.csv` in this directory

### Dataset Information:

- **Name**: Cookie Cats Mobile Game A/B Test
- **Source**: Kaggle
- **Size**: ~90,189 rows
- **Columns**:
  - `userid`: Unique player identifier
  - `version`: Experimental group (gate_30 or gate_40)
  - `sum_gamerounds`: Number of game rounds played
  - `retention_1`: 1-day retention (boolean)
  - `retention_7`: 7-day retention (boolean)

### Expected Files:

```
data/raw/
├── README.md (this file)
└── cookie_cats.csv (to be downloaded)
```

Once downloaded, track with DVC:
```bash
poetry run dvc add data/raw/cookie_cats.csv
git add data/raw/cookie_cats.csv.dvc data/raw/.gitignore
git commit -m "Add Cookie Cats dataset to DVC tracking"
```
