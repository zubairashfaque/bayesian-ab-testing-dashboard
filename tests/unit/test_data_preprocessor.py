"""
Unit tests for data preprocessor module.
"""

import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

from data.preprocessor import (
    CookieCatsPreprocessor,
    preprocess_cookie_cats_data,
)


class TestCookieCatsPreprocessor:
    """Test CookieCatsPreprocessor class."""

    def test_init_default(self):
        """Test default initialization."""
        preprocessor = CookieCatsPreprocessor()

        assert preprocessor.test_size == 0.2
        assert preprocessor.random_state == 42
        assert preprocessor.high_engagement_threshold == 50

    def test_init_custom(self):
        """Test custom initialization."""
        preprocessor = CookieCatsPreprocessor(
            test_size=0.3,
            random_state=123,
            high_engagement_threshold=100,
        )

        assert preprocessor.test_size == 0.3
        assert preprocessor.random_state == 123
        assert preprocessor.high_engagement_threshold == 100

    def test_clean_removes_duplicates(self, sample_cookie_cats_data):
        """Test that clean removes duplicate user IDs."""
        df_dup = pd.concat([sample_cookie_cats_data.head(10)] * 2)
        preprocessor = CookieCatsPreprocessor()

        df_clean = preprocessor.clean(df_dup)

        assert len(df_clean) < len(df_dup)
        assert df_clean["userid"].duplicated().sum() == 0

    def test_clean_removes_nulls(self, sample_cookie_cats_data):
        """Test that clean removes null values."""
        df_null = sample_cookie_cats_data.copy()
        df_null.loc[0, "userid"] = None

        preprocessor = CookieCatsPreprocessor()
        df_clean = preprocessor.clean(df_null)

        assert len(df_clean) < len(df_null)
        assert df_clean.isnull().sum().sum() == 0

    def test_clean_converts_retention_to_int(self, sample_cookie_cats_data):
        """Test that retention columns are converted to integers."""
        preprocessor = CookieCatsPreprocessor()
        df_clean = preprocessor.clean(sample_cookie_cats_data)

        assert df_clean["retention_1"].dtype == int
        assert df_clean["retention_7"].dtype == int

    def test_engineer_features_creates_variant(self, sample_cookie_cats_data):
        """Test that engineer_features creates variant column."""
        preprocessor = CookieCatsPreprocessor()
        df_clean = preprocessor.clean(sample_cookie_cats_data)
        df_feat = preprocessor.engineer_features(df_clean)

        assert "variant" in df_feat.columns
        assert set(df_feat["variant"].unique()) == {"Control", "Treatment"}

    def test_engineer_features_creates_engagement(self, sample_cookie_cats_data):
        """Test that engineer_features creates engagement features."""
        preprocessor = CookieCatsPreprocessor()
        df_clean = preprocessor.clean(sample_cookie_cats_data)
        df_feat = preprocessor.engineer_features(df_clean)

        assert "high_engagement" in df_feat.columns
        assert "engagement_category" in df_feat.columns
        assert "log_gamerounds" in df_feat.columns

        # Check engagement categories
        categories = df_feat["engagement_category"].unique()
        assert "Low" in categories or "Medium" in categories or "High" in categories

    def test_split_data(self, sample_cookie_cats_data):
        """Test data splitting."""
        preprocessor = CookieCatsPreprocessor(test_size=0.2, random_state=42)
        df_clean = preprocessor.clean(sample_cookie_cats_data)
        df_feat = preprocessor.engineer_features(df_clean)

        train_df, test_df = preprocessor.split_data(df_feat)

        # Check sizes
        total = len(train_df) + len(test_df)
        assert total == len(df_feat)
        assert len(test_df) / total == pytest.approx(0.2, abs=0.05)

        # Check stratification
        train_dist = train_df["version"].value_counts(normalize=True)
        test_dist = test_df["version"].value_counts(normalize=True)
        assert train_dist["gate_30"] == pytest.approx(test_dist["gate_30"], abs=0.05)

    def test_preprocess_full_pipeline(self, sample_cookie_cats_data):
        """Test full preprocessing pipeline."""
        preprocessor = CookieCatsPreprocessor()
        df_processed, train_df, test_df = preprocessor.preprocess(sample_cookie_cats_data)

        # Check all datasets are returned
        assert isinstance(df_processed, pd.DataFrame)
        assert isinstance(train_df, pd.DataFrame)
        assert isinstance(test_df, pd.DataFrame)

        # Check new features exist
        assert "variant" in df_processed.columns
        assert "high_engagement" in df_processed.columns
        assert "engagement_category" in df_processed.columns

        # Check split
        assert len(train_df) + len(test_df) == len(df_processed)

    def test_save_processed_data(self, sample_cookie_cats_data, tmp_path):
        """Test saving processed data."""
        preprocessor = CookieCatsPreprocessor()
        _, train_df, test_df = preprocessor.preprocess(sample_cookie_cats_data)

        output_dir = tmp_path / "processed"
        preprocessor.save_processed_data(train_df, test_df, output_dir)

        # Check files were created
        assert (output_dir / "train.csv").exists()
        assert (output_dir / "test.csv").exists()

        # Check files can be read
        train_loaded = pd.read_csv(output_dir / "train.csv")
        test_loaded = pd.read_csv(output_dir / "test.csv")

        assert len(train_loaded) == len(train_df)
        assert len(test_loaded) == len(test_df)


class TestPreprocessCookieCatsData:
    """Test convenience function."""

    def test_preprocess_convenience_function(self, sample_cookie_cats_data):
        """Test preprocess_cookie_cats_data function."""
        df_processed, train_df, test_df = preprocess_cookie_cats_data(
            sample_cookie_cats_data
        )

        assert isinstance(df_processed, pd.DataFrame)
        assert isinstance(train_df, pd.DataFrame)
        assert isinstance(test_df, pd.DataFrame)
        assert "variant" in df_processed.columns
