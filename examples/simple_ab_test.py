"""
Simple example of running a Bayesian A/B test.
This script demonstrates the basic workflow without requiring the actual dataset.
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from models.ab_test import BayesianABTest
from models.priors import PriorLibrary
from visualization.plots import (
    plot_effect_size_distribution,
    plot_posterior_distributions,
    create_summary_report_figure,
)


def generate_sample_data(
    n_control: int = 1000,
    n_treatment: int = 1000,
    p_control: float = 0.10,
    p_treatment: float = 0.12,
    random_seed: int = 42,
) -> tuple[pd.Series, pd.Series]:
    """
    Generate synthetic A/B test data.

    Args:
        n_control: Number of control samples.
        n_treatment: Number of treatment samples.
        p_control: True control conversion rate.
        p_treatment: True treatment conversion rate.
        random_seed: Random seed for reproducibility.

    Returns:
        Tuple of (control_data, treatment_data).
    """
    np.random.seed(random_seed)

    control_data = pd.Series(np.random.binomial(1, p_control, size=n_control))
    treatment_data = pd.Series(np.random.binomial(1, p_treatment, size=n_treatment))

    return control_data, treatment_data


def main():
    """Run simple Bayesian A/B test example."""

    print("=" * 80)
    print("Bayesian A/B Test - Simple Example")
    print("=" * 80)
    print()

    # Generate sample data
    print("1. Generating synthetic data...")
    control_data, treatment_data = generate_sample_data(
        n_control=1000,
        n_treatment=1000,
        p_control=0.10,  # 10% conversion rate
        p_treatment=0.12,  # 12% conversion rate (20% relative improvement)
        random_seed=42,
    )

    print(f"   Control: {len(control_data)} samples, {control_data.sum()} conversions")
    print(
        f"   Observed rate: {control_data.mean():.4f} ({control_data.mean()*100:.2f}%)"
    )
    print()
    print(
        f"   Treatment: {len(treatment_data)} samples, {treatment_data.sum()} conversions"
    )
    print(
        f"   Observed rate: {treatment_data.mean():.4f} ({treatment_data.mean()*100:.2f}%)"
    )
    print()

    # Select prior
    print("2. Selecting prior distribution...")
    prior = PriorLibrary.uninformative()
    print(f"   Using: {prior}")
    print()

    # Build and fit model
    print("3. Building Bayesian model...")
    model = BayesianABTest(
        prior_alpha=prior.alpha,
        prior_beta=prior.beta,
        rope_lower=-0.01,  # -1 percentage point
        rope_upper=0.01,  # +1 percentage point
    )
    print("   Model built successfully")
    print()

    print("4. Running MCMC sampling (this may take a minute)...")
    trace = model.fit(
        n_control=len(control_data),
        y_control=int(control_data.sum()),
        n_treatment=len(treatment_data),
        y_treatment=int(treatment_data.sum()),
        draws=2000,
        tune=1000,
        chains=4,
        random_seed=42,
    )
    print("   MCMC sampling completed")
    print()

    # Get posterior summary
    print("5. Posterior Summary:")
    print("-" * 80)
    summary = model.get_posterior_summary()

    print(f"\nControl Group:")
    print(f"  Mean: {summary['p_control']['mean']:.4f}")
    print(
        f"  95% HDI: [{summary['p_control']['hdi_2.5%']:.4f}, {summary['p_control']['hdi_97.5%']:.4f}]"
    )

    print(f"\nTreatment Group:")
    print(f"  Mean: {summary['p_treatment']['mean']:.4f}")
    print(
        f"  95% HDI: [{summary['p_treatment']['hdi_2.5%']:.4f}, {summary['p_treatment']['hdi_97.5%']:.4f}]"
    )

    print(f"\nEffect Size (Treatment - Control):")
    print(f"  Mean: {summary['delta']['mean']:.4f}")
    print(
        f"  95% HDI: [{summary['delta']['hdi_2.5%']:.4f}, {summary['delta']['hdi_97.5%']:.4f}]"
    )

    print(f"\nRelative Uplift:")
    print(f"  Mean: {summary['relative_uplift']['mean']:.2%}")
    print(
        f"  95% HDI: [{summary['relative_uplift']['hdi_2.5%']:.2%}, {summary['relative_uplift']['hdi_97.5%']:.2%}]"
    )

    print(f"\nProbability Treatment is Better:")
    print(f"  {summary['prob_b_better']['mean']:.2%}")
    print()

    # Make decision
    print("6. Decision Analysis:")
    print("-" * 80)
    decision = model.get_decision(threshold=0.95)

    print(f"\nDecision: {decision['decision'].upper()}")
    print(f"\nRecommendation:")
    print(f"  {decision['recommendation']}")
    print()

    # Generate visualizations
    print("7. Generating visualizations...")
    try:
        import matplotlib.pyplot as plt

        # Posterior distributions
        fig1 = plot_posterior_distributions(trace)
        fig1.savefig("examples/posterior_distributions.png", dpi=300, bbox_inches="tight")
        print("   ✓ Saved: examples/posterior_distributions.png")

        # Effect size distribution
        fig2 = plot_effect_size_distribution(trace)
        fig2.savefig("examples/effect_size_distribution.png", dpi=300, bbox_inches="tight")
        print("   ✓ Saved: examples/effect_size_distribution.png")

        # Summary report
        fig3 = create_summary_report_figure(trace, control_data, treatment_data)
        fig3.savefig("examples/summary_report.png", dpi=300, bbox_inches="tight")
        print("   ✓ Saved: examples/summary_report.png")

        plt.close("all")

    except Exception as e:
        print(f"   Warning: Could not save plots: {e}")

    print()
    print("=" * 80)
    print("Analysis Complete!")
    print("=" * 80)
    print()
    print("Next steps:")
    print("  1. Download real Cookie Cats dataset from Kaggle")
    print("  2. Run analysis: poetry run python examples/cookie_cats_analysis.py")
    print("  3. Launch dashboard: poetry run streamlit run streamlit_app/app.py")
    print()


if __name__ == "__main__":
    main()
