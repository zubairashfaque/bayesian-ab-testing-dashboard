"""
Data preprocessing module for Cookie Cats A/B test dataset.
Handles data cleaning, feature engineering, and train/test splitting.
"""

import logging
from pathlib import Path
from typing import Optional, Tuple

import pandas as pd
from sklearn.model_selection import train_test_split

logger = logging.getLogger(__name__)


class CookieCatsPreprocessor:
    """Preprocess Cookie Cats A/B test data."""

    def __init__(
        self,
        test_size: float = 0.2,
        random_state: int = 42,
        high_engagement_threshold: int = 50,
    ):
        """
        Initialize preprocessor.

        Args:
            test_size: Proportion of data for test set (0-1).
            random_state: Random seed for reproducibility.
            high_engagement_threshold: Minimum game rounds for high engagement flag.
        """
        self.test_size = test_size
        self.random_state = random_state
        self.high_engagement_threshold = high_engagement_threshold

    def clean(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Clean the data.

        Args:
            df: Raw DataFrame.

        Returns:
            Cleaned DataFrame.
        """
        df_clean = df.copy()

        # Remove duplicates
        n_duplicates = df_clean.duplicated(subset=["userid"]).sum()
        if n_duplicates > 0:
            logger.warning(f"Removing {n_duplicates} duplicate user IDs")
            df_clean = df_clean.drop_duplicates(subset=["userid"], keep="first")

        # Drop rows with missing values
        n_missing = df_clean.isnull().any(axis=1).sum()
        if n_missing > 0:
            logger.warning(f"Removing {n_missing} rows with missing values")
            df_clean = df_clean.dropna()

        # Convert retention columns to integers (0/1)
        df_clean["retention_1"] = df_clean["retention_1"].astype(int)
        df_clean["retention_7"] = df_clean["retention_7"].astype(int)

        logger.info(f"Cleaned data: {len(df_clean)} rows remaining")

        return df_clean

    def engineer_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Create new features from existing data.

        Args:
            df: Cleaned DataFrame.

        Returns:
            DataFrame with additional features.
        """
        df_feat = df.copy()

        # Map version to readable labels
        df_feat["variant"] = df_feat["version"].map(
            {"gate_30": "Control", "gate_40": "Treatment"}
        )

        # Create engagement level flag
        df_feat["high_engagement"] = (
            df_feat["sum_gamerounds"] >= self.high_engagement_threshold
        ).astype(int)

        # Create engagement category
        def categorize_engagement(rounds):
            if rounds == 0:
                return "None"
            elif rounds < 10:
                return "Low"
            elif rounds < self.high_engagement_threshold:
                return "Medium"
            else:
                return "High"

        df_feat["engagement_category"] = df_feat["sum_gamerounds"].apply(
            categorize_engagement
        )

        # Log-transform game rounds (add 1 to handle 0 values)
        import numpy as np

        df_feat["log_gamerounds"] = np.log1p(df_feat["sum_gamerounds"])

        logger.info(f"Created {len(df_feat.columns) - len(df.columns)} new features")

        return df_feat

    def split_data(
        self, df: pd.DataFrame, stratify_col: Optional[str] = "version"
    ) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """
        Split data into train and test sets.

        Args:
            df: Preprocessed DataFrame.
            stratify_col: Column to stratify split by (maintains proportion).

        Returns:
            Tuple of (train_df, test_df).
        """
        stratify = df[stratify_col] if stratify_col else None

        train_df, test_df = train_test_split(
            df,
            test_size=self.test_size,
            random_state=self.random_state,
            stratify=stratify,
        )

        logger.info(f"Split data: {len(train_df)} train, {len(test_df)} test")

        # Log distribution of variants
        if stratify_col:
            train_dist = train_df[stratify_col].value_counts(normalize=True)
            test_dist = test_df[stratify_col].value_counts(normalize=True)
            logger.info(f"Train distribution:\n{train_dist}")
            logger.info(f"Test distribution:\n{test_dist}")

        return train_df, test_df

    def preprocess(
        self, df: pd.DataFrame
    ) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
        """
        Full preprocessing pipeline: clean, engineer features, and split.

        Args:
            df: Raw DataFrame.

        Returns:
            Tuple of (full_processed_df, train_df, test_df).
        """
        logger.info("Starting preprocessing pipeline")

        # Clean data
        df_clean = self.clean(df)

        # Engineer features
        df_processed = self.engineer_features(df_clean)

        # Split data
        train_df, test_df = self.split_data(df_processed)

        logger.info("Preprocessing pipeline completed")

        return df_processed, train_df, test_df

    def save_processed_data(
        self,
        train_df: pd.DataFrame,
        test_df: pd.DataFrame,
        output_dir: Path = Path("data/processed"),
    ) -> None:
        """
        Save processed data to CSV files.

        Args:
            train_df: Training DataFrame.
            test_df: Test DataFrame.
            output_dir: Directory to save files.
        """
        output_dir.mkdir(parents=True, exist_ok=True)

        train_path = output_dir / "train.csv"
        test_path = output_dir / "test.csv"

        train_df.to_csv(train_path, index=False)
        test_df.to_csv(test_path, index=False)

        logger.info(f"Saved train data to {train_path}")
        logger.info(f"Saved test data to {test_path}")


def preprocess_cookie_cats_data(
    df: pd.DataFrame,
    test_size: float = 0.2,
    random_state: int = 42,
    high_engagement_threshold: int = 50,
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Convenience function to preprocess Cookie Cats data.

    Args:
        df: Raw DataFrame.
        test_size: Test set proportion.
        random_state: Random seed.
        high_engagement_threshold: Threshold for high engagement flag.

    Returns:
        Tuple of (full_processed_df, train_df, test_df).
    """
    preprocessor = CookieCatsPreprocessor(test_size, random_state, high_engagement_threshold)
    return preprocessor.preprocess(df)
