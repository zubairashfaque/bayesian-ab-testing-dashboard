"""
Prior Library Page - Explore and compare different prior distributions.
"""

import sys
from pathlib import Path

import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
from scipy import stats

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

from models.priors import PriorLibrary, BetaPrior

st.set_page_config(page_title="Prior Library", page_icon="📚", layout="wide")

st.title("📚 Prior Distribution Library")
st.markdown("---")

st.markdown(
    """
    Explore the different prior distributions available for Bayesian A/B testing.
    Priors encode your beliefs about conversion rates before seeing the data.
    """
)

st.markdown("---")

# Get all available priors
all_priors = PriorLibrary.list_all()

# Create tabs for different priors
st.subheader("Available Prior Distributions")

col1, col2 = st.columns([1, 2])

with col1:
    st.markdown("### Select Priors to Compare")

    selected_priors = []
    for name, prior in all_priors.items():
        if st.checkbox(name, value=(name == "Weakly Informative")):
            selected_priors.append((name, prior))

    # Custom prior
    st.markdown("---")
    st.markdown("### Create Custom Prior")

    use_custom = st.checkbox("Add Custom Prior")

    if use_custom:
        custom_alpha = st.slider("Alpha (α)", 0.1, 50.0, 1.0, 0.1)
        custom_beta = st.slider("Beta (β)", 0.1, 50.0, 1.0, 0.1)
        custom_name = st.text_input("Name", "Custom")

        custom_prior = BetaPrior(
            alpha=custom_alpha, beta=custom_beta, name=custom_name
        )
        selected_priors.append((custom_name, custom_prior))

with col2:
    if selected_priors:
        st.markdown("### Prior Distributions Visualization")

        # Plot distributions
        fig, ax = plt.subplots(figsize=(10, 6))

        x = np.linspace(0, 1, 1000)

        colors = plt.cm.tab10(np.linspace(0, 1, len(selected_priors)))

        for (name, prior), color in zip(selected_priors, colors):
            y = stats.beta.pdf(x, prior.alpha, prior.beta)
            ax.plot(x, y, label=f"{name} (α={prior.alpha:.1f}, β={prior.beta:.1f})", color=color, linewidth=2)

        ax.set_xlabel("Conversion Rate", fontsize=12)
        ax.set_ylabel("Density", fontsize=12)
        ax.set_title("Prior Probability Distributions", fontsize=14, fontweight="bold")
        ax.legend(loc="best")
        ax.grid(alpha=0.3)

        st.pyplot(fig)
        plt.close()

        st.markdown("---")

        # Comparison table
        st.markdown("### Prior Statistics Comparison")

        comparison_data = []
        for name, prior in selected_priors:
            summary = prior.summary()
            mode_val = prior.mode()
            comparison_data.append(
                {
                    "Prior": name,
                    "α": f"{prior.alpha:.2f}",
                    "β": f"{prior.beta:.2f}",
                    "Mean": f"{prior.mean():.4f}",
                    "Std Dev": f"{prior.std():.4f}",
                    "Mode": f"{mode_val:.4f}" if not np.isnan(mode_val) else "N/A",
                    "95% CI": f"[{summary['95% CI lower']:.4f}, {summary['95% CI upper']:.4f}]",
                }
            )

        comparison_df = pd.DataFrame(comparison_data)
        st.dataframe(comparison_df, use_container_width=True, hide_index=True)

    else:
        st.info("👈 Select at least one prior to visualize")

st.markdown("---")

# Detailed information about each prior
st.subheader("📖 Prior Descriptions")

tabs = st.tabs(list(all_priors.keys()))

prior_descriptions = {
    "uninformative": """
    **Beta(1, 1) - Uniform Distribution**

    - **Use Case:** When you have no prior knowledge about the conversion rate
    - **Characteristics:**
        - Flat distribution across all possible values
        - Every conversion rate equally likely
        - Data dominates the posterior
    - **Best For:** Exploratory analysis, letting data speak for itself
    - **Mean:** 0.50 (50%)
    - **Interpretation:** Complete agnosticism about the true rate
    """,
    "weakly_informative": """
    **Weakly Informative Prior (default μ=0.30)**

    - **Use Case:** Mild preference for moderate conversion rates
    - **Characteristics:**
        - Centered around expected rate (default 30%)
        - Small effective sample size (n=10)
        - Still quite data-driven
        - Regularizes extreme estimates
    - **Best For:** Default choice for most A/B tests
    - **Mean:** Configurable (default 0.30)
    - **Interpretation:** Weak belief about conversion rate, easily updated by data
    """,
    "informative": """
    **Customizable Informative Prior**

    - **Use Case:** When you have strong domain knowledge
    - **Characteristics:**
        - Specify expected rate and confidence level
        - Automatically calculates α and β
        - More influential on posterior
        - Effective sample size scales with confidence
    - **Best For:** Scenarios with historical data or expert knowledge
    - **Configurable:** Expected rate (0-100%) and confidence (50-95%)
    - **Interpretation:** Incorporates specific business intelligence
    """,
    "skeptical": """
    **Skeptical Prior (default μ=0.40)**

    - **Use Case:** Testing incremental improvements where you expect small effects
    - **Characteristics:**
        - Centered around current/control rate
        - Moderate confidence (n=40 effective observations)
        - Assumes treatment similar to control
    - **Best For:** Testing optimistic claims that need strong evidence
    - **Mean:** Configurable (default 0.40)
    - **Interpretation:** "Show me strong evidence before I believe there's a difference"
    """,
    "pessimistic": """
    **Pessimistic Prior (default μ=0.20)**

    - **Use Case:** When you expect low conversion rates
    - **Characteristics:**
        - Centered around low rates (default 20%)
        - Moderate certainty (n=30 effective observations)
        - Conservative estimates
    - **Best For:** New product launch, conservative forecasting
    - **Mean:** Configurable (default 0.20)
    - **Interpretation:** "I expect relatively low performance"
    """,
    "optimistic": """
    **Optimistic Prior (default μ=0.60)**

    - **Use Case:** When you expect good conversion rates
    - **Characteristics:**
        - Centered around high rates (default 60%)
        - Moderate certainty (n=30 effective observations)
        - Optimistic but not overconfident
    - **Best For:** Established products with historically good performance
    - **Mean:** Configurable (default 0.60)
    - **Interpretation:** "I expect strong performance based on past success"
    """,
}

for tab, (name, prior) in zip(tabs, all_priors.items()):
    with tab:
        col1, col2 = st.columns([2, 1])

        with col1:
            st.markdown(prior_descriptions[name])

        with col2:
            st.markdown("**Quick Stats:**")
            summary = prior.summary()
            mode_val = prior.mode()

            st.metric("Mean", f"{prior.mean():.2%}")
            st.metric("Std Dev", f"{prior.std():.2%}")
            if not np.isnan(mode_val):
                st.metric("Mode", f"{mode_val:.2%}")
            st.metric("95% CI Lower", f"{summary['95% CI lower']:.2%}")
            st.metric("95% CI Upper", f"{summary['95% CI upper']:.2%}")

        # Visualization for this specific prior
        st.markdown("**Distribution:**")

        fig, ax = plt.subplots(figsize=(8, 4))
        x = np.linspace(0, 1, 1000)
        y = stats.beta.pdf(x, prior.alpha, prior.beta)

        ax.fill_between(x, y, alpha=0.3, color="blue")
        ax.plot(x, y, color="blue", linewidth=2)

        # Add mean and mode
        mean_val = prior.mean()
        mode_val = prior.mode()
        ax.axvline(mean_val, color="red", linestyle="--", label=f"Mean: {mean_val:.2%}")
        if not np.isnan(mode_val):
            ax.axvline(mode_val, color="green", linestyle="--", label=f"Mode: {mode_val:.2%}")

        # Add 95% CI
        ci_lower = summary["95% CI lower"]
        ci_upper = summary["95% CI upper"]
        ax.axvspan(ci_lower, ci_upper, alpha=0.2, color="orange", label="95% CI")

        ax.set_xlabel("Conversion Rate")
        ax.set_ylabel("Density")
        ax.set_title(f"{name} Prior - Beta({prior.alpha}, {prior.beta})")
        ax.legend()
        ax.grid(alpha=0.3)

        st.pyplot(fig)
        plt.close()

st.markdown("---")

# Interactive prior exploration
st.subheader("🔬 Interactive Prior Exploration")

st.markdown(
    """
    Adjust the parameters below to see how they affect the prior distribution.
    This helps build intuition about Beta distributions.
    """
)

col1, col2, col3 = st.columns([1, 1, 2])

with col1:
    alpha_interactive = st.slider("Alpha (α)", 0.1, 100.0, 2.0, 0.1, key="interactive_alpha")

with col2:
    beta_interactive = st.slider("Beta (β)", 0.1, 100.0, 2.0, 0.1, key="interactive_beta")

with col3:
    # Calculate statistics
    interactive_prior = BetaPrior(alpha=alpha_interactive, beta=beta_interactive, name="Interactive")
    interactive_summary = interactive_prior.summary()

    col_a, col_b, col_c = st.columns(3)
    inter_mode = interactive_prior.mode()
    with col_a:
        st.metric("Mean", f"{interactive_prior.mean():.2%}")
    with col_b:
        st.metric("Std Dev", f"{interactive_prior.std():.2%}")
    with col_c:
        if not np.isnan(inter_mode):
            st.metric("Mode", f"{inter_mode:.2%}")

# Plot interactive prior
fig, ax = plt.subplots(figsize=(10, 5))
x = np.linspace(0, 1, 1000)
y = stats.beta.pdf(x, interactive_prior.alpha, interactive_prior.beta)

ax.fill_between(x, y, alpha=0.4, color="purple")
ax.plot(x, y, color="purple", linewidth=2)

inter_mean = interactive_prior.mean()
inter_mode2 = interactive_prior.mode()
ax.axvline(inter_mean, color="red", linestyle="--", linewidth=2, label=f"Mean: {inter_mean:.2%}")
if not np.isnan(inter_mode2):
    ax.axvline(inter_mode2, color="green", linestyle="--", linewidth=2, label=f"Mode: {inter_mode2:.2%}")

ax.axvspan(
    interactive_summary["95% CI lower"],
    interactive_summary["95% CI upper"],
    alpha=0.2,
    color="orange",
    label="95% CI",
)

ax.set_xlabel("Conversion Rate", fontsize=12)
ax.set_ylabel("Density", fontsize=12)
ax.set_title(
    f"Interactive Prior - Beta({interactive_prior.alpha:.1f}, {interactive_prior.beta:.1f})",
    fontsize=14,
    fontweight="bold",
)
ax.legend(fontsize=11)
ax.grid(alpha=0.3)

st.pyplot(fig)
plt.close()

st.markdown("---")

# Key insights
st.subheader("💡 Key Insights")

col1, col2 = st.columns(2)

with col1:
    st.markdown(
        """
    **How α and β Work:**

    - **α** = number of successes (conversions)
    - **β** = number of failures (non-conversions)
    - **α + β** = effective sample size (strength of belief)
    - **Mean** = α / (α + β)

    **Rules of Thumb:**
    - Small α, β (< 2): Weak prior, data-driven
    - Medium α, β (2-20): Moderate influence
    - Large α, β (> 20): Strong prior, need lots of data to change
    """
    )

with col2:
    st.markdown(
        """
    **Choosing a Prior:**

    1. **No domain knowledge?** → Uninformative or Weakly Informative
    2. **Some industry benchmarks?** → Mobile Game Default
    3. **Strong historical data?** → Informative (custom)
    4. **Testing bold claims?** → Skeptical
    5. **Mature product?** → Optimistic

    **Remember:**
    - With enough data, the prior becomes less important
    - Priors should be justified and documented
    - Sensitivity analysis: try multiple priors!
    """
    )

st.markdown("---")
st.info("💡 **Next Step:** Go to 'Bayesian Analysis' page and see how different priors affect your results!")
