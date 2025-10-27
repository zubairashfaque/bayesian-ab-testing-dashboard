"""
Metrics and evaluation functions for Bayesian A/B testing.
Compute posterior summaries, credible intervals, and decision metrics.
"""

import logging
from typing import Dict, List, Optional, Tuple

import arviz as az
import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)


def compute_credible_interval(
    samples: np.ndarray, credibility: float = 0.95
) -> Tuple[float, float]:
    """
    Compute highest density interval (HDI) for posterior samples.

    Args:
        samples: Posterior samples array.
        credibility: Credibility level (default: 0.95 for 95% HDI).

    Returns:
        Tuple of (lower, upper) bounds.
    """
    hdi = az.hdi(samples, hdi_prob=credibility)
    return (float(hdi[0]), float(hdi[1]))


def compute_posterior_probability(
    samples_a: np.ndarray, samples_b: np.ndarray, comparison: str = "greater"
) -> float:
    """
    Compute probability that B is better than A.

    Args:
        samples_a: Posterior samples for variant A.
        samples_b: Posterior samples for variant B.
        comparison: Type of comparison ('greater', 'less', 'different').

    Returns:
        Probability that comparison is true.
    """
    if comparison == "greater":
        prob = np.mean(samples_b > samples_a)
    elif comparison == "less":
        prob = np.mean(samples_b < samples_a)
    elif comparison == "different":
        prob = np.mean(samples_b != samples_a)
    else:
        raise ValueError(
            f"Unknown comparison: {comparison}. "
            "Choose from: 'greater', 'less', 'different'"
        )

    return float(prob)


def compute_effect_size(
    samples_a: np.ndarray, samples_b: np.ndarray, effect_type: str = "absolute"
) -> Dict[str, float]:
    """
    Compute effect size statistics.

    Args:
        samples_a: Posterior samples for variant A (control).
        samples_b: Posterior samples for variant B (treatment).
        effect_type: Type of effect ('absolute', 'relative', 'both').

    Returns:
        Dictionary with effect size statistics.
    """
    # Absolute effect (difference)
    delta = samples_b - samples_a

    # Relative effect (uplift)
    relative_delta = (samples_b - samples_a) / samples_a

    result = {}

    if effect_type in ["absolute", "both"]:
        result["absolute_mean"] = float(np.mean(delta))
        result["absolute_median"] = float(np.median(delta))
        result["absolute_std"] = float(np.std(delta))
        result["absolute_hdi_lower"], result["absolute_hdi_upper"] = compute_credible_interval(
            delta
        )

    if effect_type in ["relative", "both"]:
        result["relative_mean"] = float(np.mean(relative_delta))
        result["relative_median"] = float(np.median(relative_delta))
        result["relative_std"] = float(np.std(relative_delta))
        result["relative_hdi_lower"], result["relative_hdi_upper"] = compute_credible_interval(
            relative_delta
        )

    return result


def compute_rope_probability(
    samples: np.ndarray, rope_lower: float = -0.01, rope_upper: float = 0.01
) -> Dict[str, float]:
    """
    Compute probability that effect is within Region of Practical Equivalence (ROPE).

    Args:
        samples: Effect size samples (delta).
        rope_lower: Lower bound of ROPE.
        rope_upper: Upper bound of ROPE.

    Returns:
        Dictionary with ROPE probabilities.
    """
    prob_in_rope = np.mean((samples >= rope_lower) & (samples <= rope_upper))
    prob_below_rope = np.mean(samples < rope_lower)
    prob_above_rope = np.mean(samples > rope_upper)

    return {
        "prob_in_rope": float(prob_in_rope),
        "prob_below_rope": float(prob_below_rope),
        "prob_above_rope": float(prob_above_rope),
        "rope_lower": rope_lower,
        "rope_upper": rope_upper,
    }


def compute_expected_loss(
    samples_a: np.ndarray, samples_b: np.ndarray
) -> Tuple[float, float]:
    """
    Compute expected loss for choosing each variant.

    Expected loss = E[max(0, other_variant - this_variant)]

    Args:
        samples_a: Posterior samples for variant A.
        samples_b: Posterior samples for variant B.

    Returns:
        Tuple of (loss_if_choose_a, loss_if_choose_b).
    """
    # Loss if we choose A (could have chosen B)
    loss_a = np.mean(np.maximum(0, samples_b - samples_a))

    # Loss if we choose B (could have chosen A)
    loss_b = np.mean(np.maximum(0, samples_a - samples_b))

    return (float(loss_a), float(loss_b))


def compute_value_remaining(
    samples_a: np.ndarray, samples_b: np.ndarray
) -> float:
    """
    Compute value remaining (expected gain from running more tests).

    Value remaining = |E[loss_a] - E[loss_b]|

    Args:
        samples_a: Posterior samples for variant A.
        samples_b: Posterior samples for variant B.

    Returns:
        Value remaining.
    """
    loss_a, loss_b = compute_expected_loss(samples_a, samples_b)
    return abs(loss_a - loss_b)


def compute_convergence_diagnostics(
    trace: az.InferenceData, var_names: Optional[List[str]] = None
) -> pd.DataFrame:
    """
    Compute MCMC convergence diagnostics.

    Args:
        trace: ArviZ InferenceData object.
        var_names: Variable names to check (None = all).

    Returns:
        DataFrame with diagnostics (R-hat, ESS, etc.).
    """
    summary = az.summary(
        trace,
        var_names=var_names,
        kind="diagnostics",
    )

    return summary


def is_converged(
    trace: az.InferenceData,
    var_names: Optional[List[str]] = None,
    rhat_threshold: float = 1.01,
    ess_threshold: int = 400,
) -> Tuple[bool, List[str]]:
    """
    Check if MCMC chains have converged.

    Args:
        trace: ArviZ InferenceData object.
        var_names: Variables to check.
        rhat_threshold: Maximum acceptable R-hat value (default: 1.01).
        ess_threshold: Minimum acceptable effective sample size (default: 400).

    Returns:
        Tuple of (is_converged, warnings).
    """
    diagnostics = compute_convergence_diagnostics(trace, var_names)

    warnings = []
    converged = True

    # Check R-hat (should be < 1.01)
    if "r_hat" in diagnostics.columns:
        high_rhat = diagnostics[diagnostics["r_hat"] > rhat_threshold]
        if not high_rhat.empty:
            converged = False
            warnings.append(
                f"High R-hat detected for: {list(high_rhat.index)}. "
                f"Max R-hat: {high_rhat['r_hat'].max():.4f}"
            )

    # Check ESS (should be > 400, ideally > 1000)
    if "ess_bulk" in diagnostics.columns:
        low_ess = diagnostics[diagnostics["ess_bulk"] < ess_threshold]
        if not low_ess.empty:
            converged = False
            warnings.append(
                f"Low ESS detected for: {list(low_ess.index)}. "
                f"Min ESS: {low_ess['ess_bulk'].min():.0f}"
            )

    if converged:
        logger.info("MCMC chains converged successfully")
    else:
        logger.warning(f"Convergence issues detected: {warnings}")

    return converged, warnings


def compute_sample_size_for_power(
    p_control: float,
    p_treatment: float,
    alpha: float = 0.05,
    power: float = 0.8,
    ratio: float = 1.0,
) -> int:
    """
    Compute required sample size for desired statistical power (frequentist).

    This is a reference calculation for comparison with Bayesian approach.

    Args:
        p_control: Expected control conversion rate.
        p_treatment: Expected treatment conversion rate.
        alpha: Significance level (default: 0.05).
        power: Desired power (default: 0.8).
        ratio: Ratio of treatment to control size (default: 1.0).

    Returns:
        Required sample size per group.
    """
    from scipy import stats

    # Z-scores
    z_alpha = stats.norm.ppf(1 - alpha / 2)
    z_beta = stats.norm.ppf(power)

    # Pooled proportion
    p_pooled = (p_control + ratio * p_treatment) / (1 + ratio)

    # Effect size
    effect = abs(p_treatment - p_control)

    # Sample size calculation
    numerator = (
        z_alpha * np.sqrt(p_pooled * (1 - p_pooled) * (1 + 1 / ratio))
        + z_beta * np.sqrt(p_control * (1 - p_control) + p_treatment * (1 - p_treatment) / ratio)
    ) ** 2

    n_control = numerator / (effect ** 2)

    return int(np.ceil(n_control))


def create_results_summary(
    trace: az.InferenceData,
    data_control: pd.Series,
    data_treatment: pd.Series,
    rope_lower: float = -0.01,
    rope_upper: float = 0.01,
) -> Dict[str, any]:
    """
    Create comprehensive results summary for A/B test.

    Args:
        trace: ArviZ InferenceData with posterior samples.
        data_control: Control group outcome data.
        data_treatment: Treatment group outcome data.
        rope_lower: Lower ROPE bound.
        rope_upper: Upper ROPE bound.

    Returns:
        Dictionary with complete results summary.
    """
    # Extract posterior samples
    p_control_samples = trace.posterior["p_control"].values.flatten()
    p_treatment_samples = trace.posterior["p_treatment"].values.flatten()
    delta_samples = trace.posterior["delta"].values.flatten()

    # Compute metrics
    results = {
        "sample_sizes": {
            "control": len(data_control),
            "treatment": len(data_treatment),
        },
        "observed_rates": {
            "control": float(data_control.mean()),
            "treatment": float(data_treatment.mean()),
        },
        "posterior_control": {
            "mean": float(np.mean(p_control_samples)),
            "median": float(np.median(p_control_samples)),
            "std": float(np.std(p_control_samples)),
            "hdi": compute_credible_interval(p_control_samples),
        },
        "posterior_treatment": {
            "mean": float(np.mean(p_treatment_samples)),
            "median": float(np.median(p_treatment_samples)),
            "std": float(np.std(p_treatment_samples)),
            "hdi": compute_credible_interval(p_treatment_samples),
        },
        "effect_size": compute_effect_size(
            p_control_samples, p_treatment_samples, effect_type="both"
        ),
        "probability_b_better": compute_posterior_probability(
            p_control_samples, p_treatment_samples, "greater"
        ),
        "rope_analysis": compute_rope_probability(delta_samples, rope_lower, rope_upper),
        "expected_loss": {
            "choose_control": compute_expected_loss(p_control_samples, p_treatment_samples)[0],
            "choose_treatment": compute_expected_loss(p_control_samples, p_treatment_samples)[1],
        },
        "value_remaining": compute_value_remaining(p_control_samples, p_treatment_samples),
    }

    # Add convergence diagnostics
    converged, warnings = is_converged(trace)
    results["convergence"] = {
        "converged": converged,
        "warnings": warnings,
    }

    return results
