"""
Bayesian A/B test model using PyMC.
Implements Beta-Binomial model for conversion rate analysis.
"""

import logging
from typing import Dict, Optional, Tuple

import arviz as az
import numpy as np
import pandas as pd
import pymc as pm

logger = logging.getLogger(__name__)


class BayesianABTest:
    """
    Bayesian A/B test using Beta-Binomial conjugate model.

    Model:
        Priors:
            p_A ~ Beta(alpha, beta)
            p_B ~ Beta(alpha, beta)

        Likelihood:
            y_A ~ Binomial(n_A, p_A)
            y_B ~ Binomial(n_B, p_B)

        Derived quantities:
            delta = p_B - p_A  (effect size)
            prob_b_better = P(p_B > p_A)
    """

    def __init__(
        self,
        prior_alpha: float = 1.0,
        prior_beta: float = 1.0,
        rope_lower: float = -0.01,
        rope_upper: float = 0.01,
    ):
        """
        Initialize Bayesian A/B test model.

        Args:
            prior_alpha: Alpha parameter for Beta prior.
            prior_beta: Beta parameter for Beta prior.
            rope_lower: Lower bound of Region of Practical Equivalence (ROPE).
            rope_upper: Upper bound of ROPE.
        """
        self.prior_alpha = prior_alpha
        self.prior_beta = prior_beta
        self.rope_lower = rope_lower
        self.rope_upper = rope_upper

        self.model: Optional[pm.Model] = None
        self.trace: Optional[az.InferenceData] = None
        self.summary: Optional[pd.DataFrame] = None

    def build_model(
        self, n_control: int, y_control: int, n_treatment: int, y_treatment: int
    ) -> pm.Model:
        """
        Build PyMC model for A/B test.

        Args:
            n_control: Number of trials in control group.
            y_control: Number of conversions in control group.
            n_treatment: Number of trials in treatment group.
            y_treatment: Number of conversions in treatment group.

        Returns:
            PyMC model object.
        """
        logger.info("Building Bayesian A/B test model")
        logger.info(
            f"Control: {y_control}/{n_control} "
            f"({y_control/n_control:.2%} conversion)"
        )
        logger.info(
            f"Treatment: {y_treatment}/{n_treatment} "
            f"({y_treatment/n_treatment:.2%} conversion)"
        )

        with pm.Model() as model:
            # Priors for conversion rates
            p_control = pm.Beta(
                "p_control", alpha=self.prior_alpha, beta=self.prior_beta
            )
            p_treatment = pm.Beta(
                "p_treatment", alpha=self.prior_alpha, beta=self.prior_beta
            )

            # Likelihood
            y_A = pm.Binomial(
                "y_control", n=n_control, p=p_control, observed=y_control
            )
            y_B = pm.Binomial(
                "y_treatment", n=n_treatment, p=p_treatment, observed=y_treatment
            )

            # Derived quantities
            delta = pm.Deterministic("delta", p_treatment - p_control)
            relative_uplift = pm.Deterministic(
                "relative_uplift", (p_treatment - p_control) / p_control
            )

            # Probability that treatment is better
            prob_b_better = pm.Deterministic(
                "prob_b_better", pm.math.switch(p_treatment > p_control, 1.0, 0.0)
            )

        self.model = model
        logger.info("Model built successfully")

        return model

    def fit(
        self,
        n_control: int,
        y_control: int,
        n_treatment: int,
        y_treatment: int,
        draws: int = 2000,
        tune: int = 1000,
        chains: int = 4,
        target_accept: float = 0.95,
        random_seed: int = 42,
    ) -> az.InferenceData:
        """
        Fit the model using MCMC sampling.

        Args:
            n_control: Number of trials in control.
            y_control: Number of conversions in control.
            n_treatment: Number of trials in treatment.
            y_treatment: Number of conversions in treatment.
            draws: Number of MCMC samples per chain.
            tune: Number of tuning samples.
            chains: Number of MCMC chains.
            target_accept: Target acceptance rate for NUTS sampler.
            random_seed: Random seed for reproducibility.

        Returns:
            ArviZ InferenceData object with posterior samples.
        """
        # Build model
        self.build_model(n_control, y_control, n_treatment, y_treatment)

        logger.info(
            f"Starting MCMC sampling: {draws} draws, {tune} tune, {chains} chains"
        )

        with self.model:
            # Sample from posterior
            self.trace = pm.sample(
                draws=draws,
                tune=tune,
                chains=chains,
                target_accept=target_accept,
                random_seed=random_seed,
                return_inferencedata=True,
            )

        logger.info("MCMC sampling completed")

        # Generate summary
        self.summary = az.summary(
            self.trace,
            var_names=["p_control", "p_treatment", "delta", "relative_uplift"],
        )

        logger.info(f"\nPosterior summary:\n{self.summary}")

        return self.trace

    def get_posterior_summary(self) -> Dict[str, Dict[str, float]]:
        """
        Get summary statistics of posterior distributions.

        Returns:
            Dictionary with summary stats for each parameter.
        """
        if self.trace is None:
            raise ValueError("Model must be fit first. Call fit() method.")

        summary_dict = {}

        for var in ["p_control", "p_treatment", "delta", "relative_uplift"]:
            samples = self.trace.posterior[var].values.flatten()

            summary_dict[var] = {
                "mean": float(np.mean(samples)),
                "median": float(np.median(samples)),
                "std": float(np.std(samples)),
                "hdi_2.5%": float(np.percentile(samples, 2.5)),
                "hdi_97.5%": float(np.percentile(samples, 97.5)),
            }

        # Add probability that treatment is better
        prob_b_better_samples = self.trace.posterior["prob_b_better"].values.flatten()
        summary_dict["prob_b_better"] = {
            "mean": float(np.mean(prob_b_better_samples)),
        }

        return summary_dict

    def get_decision(self, threshold: float = 0.95) -> Dict[str, any]:
        """
        Make a decision based on posterior.

        Args:
            threshold: Probability threshold for making decision (default: 0.95).

        Returns:
            Dictionary with decision and supporting info.
        """
        if self.trace is None:
            raise ValueError("Model must be fit first. Call fit() method.")

        summary = self.get_posterior_summary()

        prob_b_better = summary["prob_b_better"]["mean"]
        delta_mean = summary["delta"]["mean"]
        delta_hdi = (summary["delta"]["hdi_2.5%"], summary["delta"]["hdi_97.5%"])

        # Check if delta is within ROPE
        in_rope = (delta_hdi[0] >= self.rope_lower) and (
            delta_hdi[1] <= self.rope_upper
        )

        # Make decision
        if in_rope:
            decision = "equivalent"
            recommendation = (
                "No practical difference detected. Both variants perform similarly."
            )
        elif prob_b_better >= threshold:
            decision = "treatment_better"
            recommendation = (
                f"Treatment is better with {prob_b_better:.1%} probability. "
                f"Expected uplift: {delta_mean:.2%}"
            )
        elif prob_b_better <= (1 - threshold):
            decision = "control_better"
            recommendation = (
                f"Control is better with {1-prob_b_better:.1%} probability. "
                f"Expected drop: {delta_mean:.2%}"
            )
        else:
            decision = "inconclusive"
            recommendation = (
                f"Insufficient evidence to make decision. "
                f"Probability treatment is better: {prob_b_better:.1%}"
            )

        return {
            "decision": decision,
            "recommendation": recommendation,
            "prob_b_better": prob_b_better,
            "delta_mean": delta_mean,
            "delta_hdi": delta_hdi,
            "rope": (self.rope_lower, self.rope_upper),
            "threshold": threshold,
        }


def run_bayesian_ab_test(
    data_control: pd.Series,
    data_treatment: pd.Series,
    prior_alpha: float = 1.0,
    prior_beta: float = 1.0,
    **mcmc_kwargs,
) -> Tuple[BayesianABTest, az.InferenceData]:
    """
    Convenience function to run Bayesian A/B test.

    Args:
        data_control: Binary outcome data for control group (0/1).
        data_treatment: Binary outcome data for treatment group (0/1).
        prior_alpha: Alpha for Beta prior.
        prior_beta: Beta for Beta prior.
        **mcmc_kwargs: Additional arguments for MCMC sampling.

    Returns:
        Tuple of (fitted model, trace).
    """
    n_control = len(data_control)
    y_control = int(data_control.sum())
    n_treatment = len(data_treatment)
    y_treatment = int(data_treatment.sum())

    model = BayesianABTest(prior_alpha=prior_alpha, prior_beta=prior_beta)
    trace = model.fit(n_control, y_control, n_treatment, y_treatment, **mcmc_kwargs)

    return model, trace
