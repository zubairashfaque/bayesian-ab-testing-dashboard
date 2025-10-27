"""
Main Streamlit application for Bayesian A/B Testing Dashboard.
"""

import sys
from pathlib import Path

import streamlit as st

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

st.set_page_config(
    page_title="Bayesian A/B Testing Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)


def main():
    """Main application entry point."""

    # Sidebar
    with st.sidebar:
        st.title("📊 Bayesian A/B Testing")
        st.markdown("---")

        st.info(
            """
            **Bayesian A/B Testing Dashboard**

            Analyze A/B test results using Bayesian inference with PyMC.

            **Features:**
            - Beta-Binomial conjugate model
            - Posterior distributions
            - Effect size analysis
            - ROPE (Region of Practical Equivalence)
            - MCMC diagnostics
            """
        )

        st.markdown("---")
        st.markdown("### About")
        st.markdown(
            """
            Built with:
            - **PyMC** 5.x - Bayesian inference
            - **ArviZ** - Visualization
            - **Streamlit** - Dashboard
            """
        )

    # Main content
    st.title("🎯 Bayesian A/B Testing Dashboard")

    st.markdown(
        """
        Welcome to the Bayesian A/B Testing Dashboard!

        This application provides a complete Bayesian analysis workflow for A/B tests:

        1. **Upload Data** - Load your experiment data (CSV format)
        2. **Configure Analysis** - Set priors, MCMC parameters, ROPE bounds
        3. **Run Analysis** - Fit Bayesian model using PyMC
        4. **View Results** - Interactive visualizations and statistical summaries
        5. **Make Decisions** - Evidence-based recommendations

        ## Why Bayesian A/B Testing?

        ### Advantages over Frequentist Methods:

        ✅ **Intuitive Interpretation**: "94% probability B is better" vs confusing p-values

        ✅ **Flexible Stopping**: Can peek at results without multiple testing penalties

        ✅ **Complete Information**: Full posterior distribution, not just point estimates

        ✅ **Incorporates Prior Knowledge**: Use historical data to inform analysis

        ✅ **Direct Business Questions**: Answers "What's the probability of improvement?"

        ## Getting Started

        ### Data Format

        Your CSV should contain:
        - `userid`: Unique user identifier
        - `version`: Experimental group (e.g., "control", "treatment")
        - `outcome`: Binary outcome (0/1 for conversion)

        Or use the **Cookie Cats** dataset (mobile game A/B test with 90,000+ users).

        ### Quick Start

        1. Navigate to **📁 Data Upload** page
        2. Upload your CSV or use the demo dataset
        3. Configure your analysis parameters
        4. Click **Run Analysis**
        5. Explore the results!

        ---

        **Navigation**: Use the sidebar to switch between pages

        **Need Help?** Check the documentation or hover over ⓘ icons for tooltips
        """
    )

    # Quick stats section
    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            label="Supported Priors",
            value="6",
            help="Uninformative, Weakly Informative, Informative, Skeptical, Pessimistic, Optimistic",
        )

    with col2:
        st.metric(
            label="MCMC Sampler",
            value="NUTS",
            help="No-U-Turn Sampler - Advanced Hamiltonian Monte Carlo",
        )

    with col3:
        st.metric(
            label="Visualization Tools",
            value="10+",
            help="Posterior plots, trace plots, forest plots, effect size distributions, and more",
        )

    st.markdown("---")

    # Model specification
    with st.expander("📐 Mathematical Model"):
        st.latex(r"""
        \begin{align}
        \text{Priors:} \quad &p_A \sim \text{Beta}(\alpha, \beta) \\
                            &p_B \sim \text{Beta}(\alpha, \beta) \\
        \\
        \text{Likelihood:} \quad &y_A \sim \text{Binomial}(n_A, p_A) \\
                                &y_B \sim \text{Binomial}(n_B, p_B) \\
        \\
        \text{Derived:} \quad &\delta = p_B - p_A \quad \text{(effect size)} \\
                            &P(B > A) = P(p_B > p_A) \\
        \end{align}
        """)

    # Example usage
    with st.expander("💡 Example Analysis"):
        st.code(
            """
# Load data
from data.loader import load_cookie_cats_data
df = load_cookie_cats_data()

# Prepare data
control_data = df[df['version'] == 'gate_30']['retention_7']
treatment_data = df[df['version'] == 'gate_40']['retention_7']

# Run Bayesian A/B test
from models.ab_test import BayesianABTest

model = BayesianABTest(prior_alpha=1.0, prior_beta=1.0)
trace = model.fit(
    n_control=len(control_data),
    y_control=control_data.sum(),
    n_treatment=len(treatment_data),
    y_treatment=treatment_data.sum(),
    draws=2000,
    tune=1000,
    chains=4
)

# Get decision
decision = model.get_decision(threshold=0.95)
print(decision['recommendation'])
            """,
            language="python",
        )

    st.info(
        "👈 **Get started** by selecting a page from the sidebar!",
        icon="ℹ️",
    )


if __name__ == "__main__":
    main()
