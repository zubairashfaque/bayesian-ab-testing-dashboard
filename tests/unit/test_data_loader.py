"""
Unit tests for data loader module.
"""

import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

from data.loader import CookieCatsDataLoader, load_cookie_cats_data


class TestCookieCatsDataLoader:
    """Test CookieCatsDataLoader class."""

    def test_init_default_path(self):
        """Test initialization with default path."""
        loader = CookieCatsDataLoader()
        assert loader.data_path == Path("data/raw/cookie_cats.csv")

    def test_init_custom_path(self):
        """Test initialization with custom path."""
        custom_path = Path("/custom/path/data.csv")
        loader = CookieCatsDataLoader(custom_path)
        assert loader.data_path == custom_path

    def test_load_success(self, temp_csv_file):
        """Test successful data loading."""
        loader = CookieCatsDataLoader(temp_csv_file)
        df = loader.load()

        assert isinstance(df, pd.DataFrame)
        assert len(df) == 1000
        assert len(df.columns) == 5

    def test_load_missing_file(self):
        """Test loading from non-existent file."""
        loader = CookieCatsDataLoader(Path("/nonexistent/file.csv"))

        with pytest.raises(FileNotFoundError) as exc_info:
            loader.load()

        assert "Dataset not found" in str(exc_info.value)

    def test_load_with_info(self, temp_csv_file):
        """Test load_with_info method."""
        loader = CookieCatsDataLoader(temp_csv_file)
        df, info = loader.load_with_info()

        assert isinstance(df, pd.DataFrame)
        assert isinstance(info, dict)

        # Check info dictionary structure
        assert info["n_rows"] == 1000
        assert info["n_cols"] == 5
        assert "userid" in info["columns"]
        assert "version" in info["columns"]
        assert "dtypes" in info
        assert "missing" in info


class TestLoadCookieCatsData:
    """Test convenience function."""

    def test_load_cookie_cats_data(self, temp_csv_file):
        """Test load_cookie_cats_data function."""
        df = load_cookie_cats_data(temp_csv_file)

        assert isinstance(df, pd.DataFrame)
        assert len(df) > 0
        assert "userid" in df.columns
