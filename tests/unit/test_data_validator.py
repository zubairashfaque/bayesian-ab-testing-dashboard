"""
Unit tests for data validator module.
"""

import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

from data.validator import (
    CookieCatsValidator,
    DataSchema,
    validate_cookie_cats_data,
)


class TestDataSchema:
    """Test DataSchema class."""

    def test_default_schema(self):
        """Test default schema initialization."""
        schema = DataSchema()

        assert len(schema.required_columns) == 5
        assert "userid" in schema.required_columns
        assert schema.expected_versions == ["gate_30", "gate_40"]
        assert schema.min_userid == 1
        assert schema.min_gamerounds == 0

    def test_custom_schema(self):
        """Test custom schema parameters."""
        schema = DataSchema(
            required_columns=["userid", "version"],
            expected_versions=["A", "B"],
            min_userid=100,
        )

        assert len(schema.required_columns) == 2
        assert schema.expected_versions == ["A", "B"]
        assert schema.min_userid == 100


class TestCookieCatsValidator:
    """Test CookieCatsValidator class."""

    def test_validate_valid_data(self, sample_cookie_cats_data):
        """Test validation of valid data."""
        validator = CookieCatsValidator()
        is_valid, errors = validator.validate(sample_cookie_cats_data)

        assert is_valid is True
        assert len(errors) == 0

    def test_validate_missing_columns(self, sample_cookie_cats_data):
        """Test validation with missing columns."""
        df_missing = sample_cookie_cats_data.drop(columns=["userid"])
        validator = CookieCatsValidator()
        is_valid, errors = validator.validate(df_missing)

        assert is_valid is False
        assert any("Missing required columns" in e for e in errors)

    def test_validate_invalid_version(self, sample_cookie_cats_data):
        """Test validation with invalid version values."""
        df_invalid = sample_cookie_cats_data.copy()
        df_invalid.loc[0, "version"] = "invalid_version"

        validator = CookieCatsValidator()
        is_valid, errors = validator.validate(df_invalid)

        assert is_valid is False
        assert any("Invalid version values" in e for e in errors)

    def test_validate_duplicate_userids(self, sample_cookie_cats_data):
        """Test validation with duplicate user IDs."""
        df_dup = pd.concat([sample_cookie_cats_data.head(10)] * 2)

        validator = CookieCatsValidator()
        is_valid, errors = validator.validate(df_dup)

        assert is_valid is False
        assert any("duplicate user IDs" in e for e in errors)

    def test_validate_null_values(self, sample_cookie_cats_data):
        """Test validation with null values."""
        df_null = sample_cookie_cats_data.copy()
        df_null.loc[0, "userid"] = None

        validator = CookieCatsValidator()
        is_valid, errors = validator.validate(df_null)

        assert is_valid is False
        assert any("Null values" in e for e in errors)

    def test_validate_or_raise_valid(self, sample_cookie_cats_data):
        """Test validate_or_raise with valid data."""
        validator = CookieCatsValidator()
        validator.validate_or_raise(sample_cookie_cats_data)  # Should not raise

    def test_validate_or_raise_invalid(self, invalid_data):
        """Test validate_or_raise with invalid data."""
        validator = CookieCatsValidator()

        with pytest.raises(ValueError) as exc_info:
            validator.validate_or_raise(invalid_data)

        assert "Data validation failed" in str(exc_info.value)


class TestValidateCookieCatsData:
    """Test convenience function."""

    def test_validate_convenience_function(self, sample_cookie_cats_data):
        """Test validate_cookie_cats_data function."""
        is_valid, errors = validate_cookie_cats_data(sample_cookie_cats_data)

        assert is_valid is True
        assert len(errors) == 0
