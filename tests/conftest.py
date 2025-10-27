"""
Pytest configuration and shared fixtures for testing.
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))


@pytest.fixture
def sample_cookie_cats_data():
    """Create sample Cookie Cats dataset for testing."""
    np.random.seed(42)

    n_samples = 1000

    # Generate realistic test data
    data = {
        "userid": range(1, n_samples + 1),
        "version": np.random.choice(["gate_30", "gate_40"], size=n_samples),
        "sum_gamerounds": np.random.poisson(50, size=n_samples),
        "retention_1": np.random.binomial(1, 0.45, size=n_samples),
        "retention_7": np.random.binomial(1, 0.18, size=n_samples),
    }

    return pd.DataFrame(data)


@pytest.fixture
def sample_control_data():
    """Create sample control group data."""
    np.random.seed(42)
    return pd.Series(np.random.binomial(1, 0.45, size=500))


@pytest.fixture
def sample_treatment_data():
    """Create sample treatment group data."""
    np.random.seed(42)
    return pd.Series(np.random.binomial(1, 0.50, size=500))


@pytest.fixture
def temp_csv_file(tmp_path, sample_cookie_cats_data):
    """Create temporary CSV file for testing."""
    csv_path = tmp_path / "test_data.csv"
    sample_cookie_cats_data.to_csv(csv_path, index=False)
    return csv_path


@pytest.fixture
def invalid_data():
    """Create invalid dataset for validation testing."""
    return pd.DataFrame({
        "userid": [1, 2, 2, 4],  # Duplicate ID
        "version": ["gate_30", "gate_40", "invalid", "gate_30"],  # Invalid version
        "sum_gamerounds": [10, 20, -5, 30],  # Negative value
        "retention_1": [1, 0, 2, 1],  # Invalid retention value
        "retention_7": [1, None, 0, 1],  # Missing value
    })
