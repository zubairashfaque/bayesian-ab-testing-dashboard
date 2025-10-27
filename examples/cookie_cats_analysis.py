"""
Bayesian A/B Test Analysis on Cookie Cats Dataset.
This script runs a complete analysis on the real Cookie Cats mobile game data.
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from data.loader import load_cookie_cats_data
from data.validator import CookieCatsValidator
from data.preprocessor import CookieCatsPreprocessor
from models.ab_test import BayesianABTest
from models.priors import PriorLibrary
from visualization.plots import (
    plot_posterior_distributions,
    plot_effect_size_distribution,
    create_summary_report_figure,
)


def main():
    """Run Bayesian A/B test on Cookie Cats dataset."""

    print("=" * 80)
    print("Bayesian A/B Test - Cookie Cats Dataset Analysis")
    print("=" * 80)
    print()

    # Step 1: Load data
    print("1. Loading Cookie Cats dataset...")
    try:
        df = load_cookie_cats_data()
        print(f"   ✓ Loaded {len(df):,} rows and {len(df.columns)} columns")
    except FileNotFoundError as e:
        print(f"   ✗ Error: {e}")
        print()
        print("Please download the dataset first:")
        print("  1. Go to: https://www.kaggle.com/datasets/yufengsui/mobile-games-ab-testing")
        print("  2. Download cookie_cats.csv")
        print("  3. Place it in: data/raw/cookie_cats.csv")
        print()
        return
    print()

    # Step 2: Validate data
    print("2. Validating data quality...")
    validator = CookieCatsValidator()
    is_valid, errors = validator.validate(df)
    if not is_valid:
        print(f"   ✗ Validation failed:")
        for error in errors:
            print(f"      - {error}")
        return
    print("   ✓ Data validation passed")
    print()

    # Step 3: Preprocess data
    print("3. Preprocessing data...")
    preprocessor = CookieCatsPreprocessor(test_size=0.2, random_state=42)
    df_processed, train_df, test_df = preprocessor.preprocess(df)
    print(f"   ✓ Train set: {len(train_df):,} samples")
    print(f"   ✓ Test set: {len(test_df):,} samples")
    print()

    # Step 4: Prepare data for analysis (7-day retention)
    print("4. Preparing data for Bayesian analysis...")
    control_data = train_df[train_df["version"] == "gate_30"]["retention_7"]
    treatment_data = train_df[train_df["version"] == "gate_40"]["retention_7"]

    print(f"   Control (gate_30):")
    print(
        f"      {control_data.sum():,} / {len(control_data):,} = {control_data.mean():.4f} ({control_data.mean()*100:.2f}%)"
    )
    print(f"   Treatment (gate_40):")
    print(
        f"      {treatment_data.sum():,} / {len(treatment_data):,} = {treatment_data.mean():.4f} ({treatment_data.mean()*100:.2f}%)"
    )
    print()

    # Step 5: Select prior
    print("5. Selecting prior distribution...")
    prior = PriorLibrary.weakly_informative(expected_rate=0.18)
    print(f"   Using: {prior}")
    print()

    # Step 6: Build and fit model
    print("6. Building Bayesian model...")
    model = BayesianABTest(
        prior_alpha=prior.alpha,
        prior_beta=prior.beta,
        rope_lower=-0.01,  # -1 percentage point
        rope_upper=0.01,  # +1 percentage point
    )
    print("   ✓ Model built successfully")
    print()

    print("7. Running MCMC sampling (this may take 2-3 minutes)...")
    print("   (Sampling 2000 draws x 4 chains = 8000 total samples)")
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
    print("   ✓ MCMC sampling completed")
    print()

    # Step 7: Posterior summary
    print("8. Posterior Summary:")
    print("-" * 80)
    summary = model.get_posterior_summary()

    print(f"\nControl Group (gate_30):")
    print(f"  Mean: {summary['p_control']['mean']:.4f}")
    print(
        f"  95% HDI: [{summary['p_control']['hdi_2.5%']:.4f}, {summary['p_control']['hdi_97.5%']:.4f}]"
    )

    print(f"\nTreatment Group (gate_40):")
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

    # Step 8: Decision
    print("9. Decision Analysis:")
    print("-" * 80)
    decision = model.get_decision(threshold=0.95)

    print(f"\nDecision: {decision['decision'].upper()}")
    print(f"\nRecommendation:")
    print(f"  {decision['recommendation']}")
    print()

    # Step 9: Generate visualizations
    print("10. Generating visualizations...")
    try:
        import matplotlib.pyplot as plt

        # Posterior distributions
        fig1 = plot_posterior_distributions(trace)
        fig1.savefig(
            "examples/cookie_cats_posterior.png", dpi=300, bbox_inches="tight"
        )
        print("   ✓ Saved: examples/cookie_cats_posterior.png")

        # Effect size distribution
        fig2 = plot_effect_size_distribution(trace)
        fig2.savefig(
            "examples/cookie_cats_effect_size.png", dpi=300, bbox_inches="tight"
        )
        print("   ✓ Saved: examples/cookie_cats_effect_size.png")

        # Summary report
        fig3 = create_summary_report_figure(trace, control_data, treatment_data)
        fig3.savefig(
            "examples/cookie_cats_summary.png", dpi=300, bbox_inches="tight"
        )
        print("   ✓ Saved: examples/cookie_cats_summary.png")

        plt.close("all")

    except Exception as e:
        print(f"   Warning: Could not save plots: {e}")

    print()
    print("=" * 80)
    print("Analysis Complete!")
    print("=" * 80)
    print()
    print("Key Findings:")
    print(f"  • Control retention: {control_data.mean():.2%}")
    print(f"  • Treatment retention: {treatment_data.mean():.2%}")
    print(f"  • Effect size: {summary['delta']['mean']:.4f}")
    print(f"  • Probability B > A: {summary['prob_b_better']['mean']:.2%}")
    print()
    print("Next steps:")
    print("  1. View generated plots in examples/")
    print("  2. Launch dashboard: poetry run streamlit run streamlit_app/app.py")
    print()


if __name__ == "__main__":
    main()
