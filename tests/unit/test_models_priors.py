"""
Unit tests for prior distributions module.
"""

import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

from models.priors import BetaPrior, PriorLibrary, get_prior


class TestBetaPrior:
    """Test BetaPrior class."""

    def test_init(self):
        """Test initialization."""
        prior = BetaPrior(alpha=2, beta=3, name="Test")

        assert prior.alpha == 2
        assert prior.beta == 3
        assert prior.name == "Test"

    def test_init_invalid_params(self):
        """Test initialization with invalid parameters."""
        with pytest.raises(ValueError):
            BetaPrior(alpha=-1, beta=2)

        with pytest.raises(ValueError):
            BetaPrior(alpha=2, beta=0)

    def test_mean(self):
        """Test mean calculation."""
        prior = BetaPrior(alpha=2, beta=8)
        assert prior.mean() == pytest.approx(0.2, abs=0.01)

    def test_variance(self):
        """Test variance calculation."""
        prior = BetaPrior(alpha=2, beta=8)
        var = prior.variance()
        assert var > 0
        assert var < 1

    def test_std(self):
        """Test standard deviation."""
        prior = BetaPrior(alpha=2, beta=8)
        std = prior.std()
        assert std == pytest.approx(np.sqrt(prior.variance()))

    def test_credible_interval(self):
        """Test credible interval calculation."""
        prior = BetaPrior(alpha=10, beta=10)
        lower, upper = prior.credible_interval(alpha=0.95)

        assert 0 < lower < upper < 1
        assert upper - lower < 1  # Interval should be reasonable

    def test_sample(self):
        """Test sampling from prior."""
        prior = BetaPrior(alpha=10, beta=10)
        samples = prior.sample(size=1000, random_state=42)

        assert len(samples) == 1000
        assert all(0 <= s <= 1 for s in samples)
        assert np.mean(samples) == pytest.approx(0.5, abs=0.05)

    def test_summary(self):
        """Test summary statistics."""
        prior = BetaPrior(alpha=10, beta=10)
        summary = prior.summary()

        assert "alpha" in summary
        assert "beta" in summary
        assert "mean" in summary
        assert "std" in summary
        assert "95% CI lower" in summary
        assert "95% CI upper" in summary


class TestPriorLibrary:
    """Test PriorLibrary class."""

    def test_uninformative(self):
        """Test uninformative prior."""
        prior = PriorLibrary.uninformative()

        assert prior.alpha == 1.0
        assert prior.beta == 1.0
        assert prior.mean() == pytest.approx(0.5)

    def test_weakly_informative(self):
        """Test weakly informative prior."""
        prior = PriorLibrary.weakly_informative(expected_rate=0.3)

        # Should be centered around 0.3
        assert prior.mean() == pytest.approx(0.3, abs=0.05)
        # Should have moderate variance (weak information)
        assert prior.std() > 0.1

    def test_informative(self):
        """Test informative prior."""
        prior = PriorLibrary.informative(expected_rate=0.4, confidence=0.8)

        assert prior.mean() == pytest.approx(0.4, abs=0.05)
        # Higher confidence = lower variance
        assert prior.std() < 0.15

    def test_skeptical(self):
        """Test skeptical prior."""
        prior = PriorLibrary.skeptical(expected_rate=0.4)

        assert prior.mean() == pytest.approx(0.4, abs=0.05)

    def test_pessimistic(self):
        """Test pessimistic prior."""
        prior = PriorLibrary.pessimistic(expected_rate=0.2)

        assert prior.mean() == pytest.approx(0.2, abs=0.05)

    def test_optimistic(self):
        """Test optimistic prior."""
        prior = PriorLibrary.optimistic(expected_rate=0.6)

        assert prior.mean() == pytest.approx(0.6, abs=0.05)

    def test_list_all(self):
        """Test list_all method."""
        priors = PriorLibrary.list_all()

        assert isinstance(priors, dict)
        assert "uninformative" in priors
        assert "weakly_informative" in priors
        assert "informative" in priors
        assert len(priors) >= 6


class TestGetPrior:
    """Test get_prior convenience function."""

    def test_get_uninformative(self):
        """Test getting uninformative prior."""
        prior = get_prior("uninformative")
        assert prior.alpha == 1.0
        assert prior.beta == 1.0

    def test_get_weakly_informative(self):
        """Test getting weakly informative prior."""
        prior = get_prior("weakly_informative", expected_rate=0.3)
        assert prior.mean() == pytest.approx(0.3, abs=0.05)

    def test_get_informative(self):
        """Test getting informative prior."""
        prior = get_prior("informative", expected_rate=0.4, confidence=0.8)
        assert prior.mean() == pytest.approx(0.4, abs=0.05)

    def test_get_invalid_type(self):
        """Test getting invalid prior type."""
        with pytest.raises(ValueError) as exc_info:
            get_prior("nonexistent")

        assert "Unknown prior type" in str(exc_info.value)
