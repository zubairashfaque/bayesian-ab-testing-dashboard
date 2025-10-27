"""
Prior distribution definitions for Bayesian A/B testing.
Provides different prior specifications with interpretations.
"""

import logging
from typing import Dict, Tuple

import numpy as np
from scipy import stats

logger = logging.getLogger(__name__)


class BetaPrior:
    """Beta prior distribution for conversion rates."""

    def __init__(self, alpha: float, beta: float, name: str = ""):
        """
        Initialize Beta prior.

        Args:
            alpha: Alpha parameter (successes + 1).
            beta: Beta parameter (failures + 1).
            name: Name/description of the prior.
        """
        if alpha <= 0 or beta <= 0:
            raise ValueError("Alpha and beta must be positive")

        self.alpha = alpha
        self.beta = beta
        self.name = name or f"Beta({alpha}, {beta})"

    def mean(self) -> float:
        """Expected value of the prior."""
        return self.alpha / (self.alpha + self.beta)

    def mode(self) -> float:
        """
        Mode of the prior distribution.

        Returns:
            Mode value, or NaN if alpha, beta <= 1.
        """
        if self.alpha > 1 and self.beta > 1:
            return (self.alpha - 1) / (self.alpha + self.beta - 2)
        return np.nan

    def variance(self) -> float:
        """Variance of the prior."""
        return (self.alpha * self.beta) / (
            (self.alpha + self.beta) ** 2 * (self.alpha + self.beta + 1)
        )

    def std(self) -> float:
        """Standard deviation of the prior."""
        return np.sqrt(self.variance())

    def credible_interval(self, alpha: float = 0.95) -> Tuple[float, float]:
        """
        Credible interval for the prior.

        Args:
            alpha: Credibility level (default: 0.95 for 95% CI).

        Returns:
            Tuple of (lower, upper) bounds.
        """
        lower_tail = (1 - alpha) / 2
        upper_tail = 1 - lower_tail

        lower = stats.beta.ppf(lower_tail, self.alpha, self.beta)
        upper = stats.beta.ppf(upper_tail, self.alpha, self.beta)

        return (lower, upper)

    def sample(self, size: int = 1000, random_state: int = 42) -> np.ndarray:
        """
        Draw samples from the prior.

        Args:
            size: Number of samples.
            random_state: Random seed.

        Returns:
            Array of samples.
        """
        np.random.seed(random_state)
        return np.random.beta(self.alpha, self.beta, size=size)

    def summary(self) -> Dict[str, float]:
        """Get summary statistics of the prior."""
        ci = self.credible_interval()

        return {
            "alpha": self.alpha,
            "beta": self.beta,
            "mean": self.mean(),
            "mode": self.mode(),
            "std": self.std(),
            "95% CI lower": ci[0],
            "95% CI upper": ci[1],
        }

    def __repr__(self) -> str:
        return (
            f"BetaPrior('{self.name}', "
            f"alpha={self.alpha}, beta={self.beta}, "
            f"mean={self.mean():.3f}, std={self.std():.3f})"
        )


# Predefined prior specifications
class PriorLibrary:
    """Library of common prior specifications."""

    @staticmethod
    def uninformative() -> BetaPrior:
        """
        Uninformative (flat) prior: Beta(1, 1) = Uniform(0, 1).

        Use when: No prior knowledge about conversion rates.
        """
        return BetaPrior(alpha=1.0, beta=1.0, name="Uninformative")

    @staticmethod
    def weakly_informative(expected_rate: float = 0.3) -> BetaPrior:
        """
        Weakly informative prior centered around expected rate.

        Args:
            expected_rate: Expected conversion rate (0-1).

        Returns:
            BetaPrior with mean ≈ expected_rate, moderate variance.

        Use when: Weak prior belief about conversion rate.
        """
        # Use small effective sample size (n=10) for weak informativeness
        n_effective = 10
        alpha = expected_rate * n_effective
        beta = (1 - expected_rate) * n_effective

        return BetaPrior(
            alpha=alpha,
            beta=beta,
            name=f"Weakly Informative (μ={expected_rate:.2f})",
        )

    @staticmethod
    def informative(expected_rate: float = 0.4, confidence: float = 0.8) -> BetaPrior:
        """
        Informative prior with strong belief about conversion rate.

        Args:
            expected_rate: Expected conversion rate (0-1).
            confidence: Confidence in prior (0-1). Higher = stronger belief.

        Returns:
            BetaPrior with specified properties.

        Use when: Strong prior knowledge from historical data.
        """
        # Map confidence to effective sample size
        # confidence 0.5 -> n=25, 0.8 -> n=50, 0.95 -> n=100
        n_effective = 25 + (confidence - 0.5) * 150

        alpha = expected_rate * n_effective
        beta = (1 - expected_rate) * n_effective

        return BetaPrior(
            alpha=alpha,
            beta=beta,
            name=f"Informative (μ={expected_rate:.2f}, conf={confidence:.2f})",
        )

    @staticmethod
    def skeptical(expected_rate: float = 0.4) -> BetaPrior:
        """
        Skeptical prior - assumes treatment is similar to control.

        Args:
            expected_rate: Current/control conversion rate.

        Returns:
            BetaPrior centered at control rate with moderate confidence.

        Use when: Testing incremental improvements, expecting small effects.
        """
        n_effective = 40  # Moderate confidence
        alpha = expected_rate * n_effective
        beta = (1 - expected_rate) * n_effective

        return BetaPrior(
            alpha=alpha,
            beta=beta,
            name=f"Skeptical (μ={expected_rate:.2f})",
        )

    @staticmethod
    def pessimistic(expected_rate: float = 0.2) -> BetaPrior:
        """
        Pessimistic prior - assumes low conversion rates.

        Args:
            expected_rate: Low expected conversion rate.

        Returns:
            BetaPrior with low mean.

        Use when: Conservative estimates needed, new product launch.
        """
        n_effective = 30
        alpha = expected_rate * n_effective
        beta = (1 - expected_rate) * n_effective

        return BetaPrior(
            alpha=alpha,
            beta=beta,
            name=f"Pessimistic (μ={expected_rate:.2f})",
        )

    @staticmethod
    def optimistic(expected_rate: float = 0.6) -> BetaPrior:
        """
        Optimistic prior - assumes high conversion rates.

        Args:
            expected_rate: High expected conversion rate.

        Returns:
            BetaPrior with high mean.

        Use when: Established product, expecting strong performance.
        """
        n_effective = 30
        alpha = expected_rate * n_effective
        beta = (1 - expected_rate) * n_effective

        return BetaPrior(
            alpha=alpha,
            beta=beta,
            name=f"Optimistic (μ={expected_rate:.2f})",
        )

    @classmethod
    def list_all(cls) -> Dict[str, BetaPrior]:
        """Get dictionary of all predefined priors."""
        return {
            "uninformative": cls.uninformative(),
            "weakly_informative": cls.weakly_informative(),
            "informative": cls.informative(),
            "skeptical": cls.skeptical(),
            "pessimistic": cls.pessimistic(),
            "optimistic": cls.optimistic(),
        }


def get_prior(
    prior_type: str = "uninformative", expected_rate: float = 0.4, **kwargs
) -> BetaPrior:
    """
    Get a prior distribution by name.

    Args:
        prior_type: Type of prior ('uninformative', 'weakly_informative', etc.).
        expected_rate: Expected conversion rate (for informative priors).
        **kwargs: Additional arguments for prior specification.

    Returns:
        BetaPrior object.
    """
    library = PriorLibrary()

    if prior_type == "uninformative":
        return library.uninformative()
    elif prior_type == "weakly_informative":
        return library.weakly_informative(expected_rate)
    elif prior_type == "informative":
        return library.informative(expected_rate, **kwargs)
    elif prior_type == "skeptical":
        return library.skeptical(expected_rate)
    elif prior_type == "pessimistic":
        return library.pessimistic(expected_rate)
    elif prior_type == "optimistic":
        return library.optimistic(expected_rate)
    else:
        raise ValueError(
            f"Unknown prior type: {prior_type}. "
            f"Choose from: {list(library.list_all().keys())}"
        )
