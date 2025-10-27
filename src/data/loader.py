"""
Data loader module for Cookie Cats A/B test dataset.
Handles loading and initial data ingestion.
"""

import logging
from pathlib import Path
from typing import Optional

import pandas as pd

logger = logging.getLogger(__name__)


class CookieCatsDataLoader:
    """Load Cookie Cats A/B test dataset from CSV."""

    def __init__(self, data_path: Optional[Path] = None):
        """
        Initialize the data loader.

        Args:
            data_path: Path to the CSV file. If None, uses default path.
        """
        if data_path is None:
            self.data_path = Path("data/raw/cookie_cats.csv")
        else:
            self.data_path = Path(data_path)

    def load(self) -> pd.DataFrame:
        """
        Load the dataset from CSV.

        Returns:
            DataFrame containing the raw data.

        Raises:
            FileNotFoundError: If the data file doesn't exist.
            pd.errors.EmptyDataError: If the file is empty.
        """
        if not self.data_path.exists():
            raise FileNotFoundError(
                f"Dataset not found at {self.data_path}. "
                "Please download it from Kaggle:\n"
                "https://www.kaggle.com/datasets/yufengsui/mobile-games-ab-testing\n"
                "See data/raw/README.md for instructions."
            )

        logger.info(f"Loading data from {self.data_path}")

        try:
            df = pd.read_csv(self.data_path)
            logger.info(f"Loaded {len(df)} rows and {len(df.columns)} columns")
            return df

        except pd.errors.EmptyDataError:
            logger.error(f"Empty data file: {self.data_path}")
            raise

        except Exception as e:
            logger.error(f"Error loading data: {str(e)}")
            raise

    def load_with_info(self) -> tuple[pd.DataFrame, dict]:
        """
        Load dataset and return basic information.

        Returns:
            Tuple of (DataFrame, info_dict) where info_dict contains:
                - n_rows: Number of rows
                - n_cols: Number of columns
                - columns: List of column names
                - dtypes: Dictionary of column data types
                - missing: Dictionary of missing value counts per column
        """
        df = self.load()

        info = {
            "n_rows": len(df),
            "n_cols": len(df.columns),
            "columns": df.columns.tolist(),
            "dtypes": df.dtypes.to_dict(),
            "missing": df.isnull().sum().to_dict(),
        }

        logger.info(f"Dataset info: {info['n_rows']} rows, {info['n_cols']} columns")

        return df, info


def load_cookie_cats_data(data_path: Optional[Path] = None) -> pd.DataFrame:
    """
    Convenience function to load Cookie Cats data.

    Args:
        data_path: Optional path to the CSV file.

    Returns:
        DataFrame containing the raw data.
    """
    loader = CookieCatsDataLoader(data_path)
    return loader.load()
