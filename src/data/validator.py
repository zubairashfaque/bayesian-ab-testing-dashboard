"""
Data validation module for Cookie Cats A/B test dataset.
Validates schema, data types, and business logic constraints.
"""

import logging
from typing import List, Optional

import pandas as pd
from pydantic import BaseModel, Field, field_validator

logger = logging.getLogger(__name__)


class DataSchema(BaseModel):
    """Expected schema for Cookie Cats dataset."""

    required_columns: List[str] = Field(
        default=["userid", "version", "sum_gamerounds", "retention_1", "retention_7"]
    )
    expected_versions: List[str] = Field(default=["gate_30", "gate_40"])
    min_userid: int = Field(default=1, gt=0)
    min_gamerounds: int = Field(default=0, ge=0)

    @field_validator("required_columns")
    @classmethod
    def validate_columns_not_empty(cls, v):
        if not v:
            raise ValueError("Required columns list cannot be empty")
        return v


class CookieCatsValidator:
    """Validate Cookie Cats A/B test data."""

    def __init__(self, schema: Optional[DataSchema] = None):
        """
        Initialize validator with schema.

        Args:
            schema: Data schema configuration. Uses default if None.
        """
        self.schema = schema or DataSchema()

    def validate(self, df: pd.DataFrame) -> tuple[bool, List[str]]:
        """
        Validate the dataset against schema.

        Args:
            df: DataFrame to validate.

        Returns:
            Tuple of (is_valid, error_messages).
        """
        errors = []

        # Check required columns
        missing_cols = set(self.schema.required_columns) - set(df.columns)
        if missing_cols:
            errors.append(f"Missing required columns: {missing_cols}")

        if errors:
            return False, errors

        # Check data types
        if not pd.api.types.is_integer_dtype(df["userid"]):
            errors.append("Column 'userid' must be integer type")

        if not pd.api.types.is_object_dtype(df["version"]):
            errors.append("Column 'version' must be string type")

        if not pd.api.types.is_numeric_dtype(df["sum_gamerounds"]):
            errors.append("Column 'sum_gamerounds' must be numeric type")

        # Check retention columns (should be boolean or 0/1)
        for col in ["retention_1", "retention_7"]:
            if col in df.columns:
                unique_vals = df[col].dropna().unique()
                if not all(v in [0, 1, True, False] for v in unique_vals):
                    errors.append(f"Column '{col}' must contain only 0/1 or True/False")

        # Check version values
        if "version" in df.columns:
            invalid_versions = set(df["version"].unique()) - set(
                self.schema.expected_versions
            )
            if invalid_versions:
                errors.append(
                    f"Invalid version values: {invalid_versions}. "
                    f"Expected: {self.schema.expected_versions}"
                )

        # Check for null values in key columns
        null_counts = df[self.schema.required_columns].isnull().sum()
        if null_counts.any():
            null_cols = null_counts[null_counts > 0].to_dict()
            errors.append(f"Null values found in: {null_cols}")

        # Check for duplicate user IDs
        if df["userid"].duplicated().any():
            n_duplicates = df["userid"].duplicated().sum()
            errors.append(f"Found {n_duplicates} duplicate user IDs")

        # Check value ranges
        if (df["userid"] < self.schema.min_userid).any():
            errors.append(f"userid values must be >= {self.schema.min_userid}")

        if (df["sum_gamerounds"] < self.schema.min_gamerounds).any():
            errors.append(f"sum_gamerounds values must be >= {self.schema.min_gamerounds}")

        is_valid = len(errors) == 0

        if is_valid:
            logger.info("Data validation passed successfully")
        else:
            logger.warning(f"Data validation failed with {len(errors)} errors")
            for error in errors:
                logger.warning(f"  - {error}")

        return is_valid, errors

    def validate_or_raise(self, df: pd.DataFrame) -> None:
        """
        Validate data and raise exception if invalid.

        Args:
            df: DataFrame to validate.

        Raises:
            ValueError: If validation fails.
        """
        is_valid, errors = self.validate(df)
        if not is_valid:
            error_msg = "Data validation failed:\n" + "\n".join(f"  - {e}" for e in errors)
            raise ValueError(error_msg)


def validate_cookie_cats_data(
    df: pd.DataFrame, schema: Optional[DataSchema] = None
) -> tuple[bool, List[str]]:
    """
    Convenience function to validate Cookie Cats data.

    Args:
        df: DataFrame to validate.
        schema: Optional schema configuration.

    Returns:
        Tuple of (is_valid, error_messages).
    """
    validator = CookieCatsValidator(schema)
    return validator.validate(df)
