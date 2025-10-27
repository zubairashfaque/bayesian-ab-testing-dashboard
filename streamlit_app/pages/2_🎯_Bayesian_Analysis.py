"""
Bayesian Analysis Page - Run A/B test with interactive controls and visualizations.
"""

import sys
from pathlib import Path

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import plotly.graph_objects as go

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

from data.loader import load_cookie_cats_data
from data.preprocessor import CookieCatsPreprocessor
from models.ab_test import BayesianABTest
from models.priors import PriorLibrary
from visualization.plots import (
    plot_posterior_distributions,
    plot_effect_size_distribution,
    create_summary_report_figure,
)

st.set_page_config(page_title="Bayesian Analysis", page_icon="🎯", layout="wide")

st.title("🎯 Bayesian A/B Test Analysis")
st.markdown("---")

# Sidebar configuration
st.sidebar.header("⚙️ Analysis Configuration")

# Prior selection
st.sidebar.subheader("1. Select Prior Distribution")
prior_options = {
    "Uninformative (Flat)": "uninformative",
    "Weakly Informative": "weakly_informative",
    "Mobile Game Default": "mobile_game_default",
    "Informative": "informative",
    "Skeptical": "skeptical",
    "Optimistic": "optimistic",
}

selected_prior_name = st.sidebar.selectbox(
    "Prior Type", list(prior_options.keys()), index=1
)

# Prior parameters (for informative priors)
if "Informative" in selected_prior_name:
    expected_rate = st.sidebar.slider(
        "Expected Conversion Rate", 0.0, 1.0, 0.4, 0.01
    )
    confidence = st.sidebar.slider("Confidence Level", 0.5, 0.95, 0.8, 0.05)
else:
    expected_rate = None
    confidence = None

# ROPE (Region of Practical Equivalence)
st.sidebar.subheader("2. Set ROPE")
st.sidebar.caption("Define the region where differences are considered negligible")
rope_percent = st.sidebar.slider(
    "ROPE Width (±%)", 0.1, 5.0, 1.0, 0.1, help="Effect sizes within this range are considered practically zero"
)
rope_lower = -rope_percent / 100
rope_upper = rope_percent / 100

# MCMC parameters
st.sidebar.subheader("3. MCMC Sampling")
draws = st.sidebar.select_slider(
    "Draws per Chain", options=[500, 1000, 2000, 4000], value=2000
)
chains = st.sidebar.select_slider("Chains", options=[2, 4, 8], value=4)
tune = st.sidebar.select_slider(
    "Tune Steps", options=[500, 1000, 2000], value=1000
)

# Decision threshold
st.sidebar.subheader("4. Decision Threshold")
decision_threshold = st.sidebar.slider(
    "Probability Threshold", 0.5, 0.99, 0.95, 0.01,
    help="Minimum probability to make a decision"
)

st.sidebar.markdown("---")
run_analysis = st.sidebar.button("▶️ Run Analysis", use_container_width=True, type="primary")


# Load and prepare data
@st.cache_data
def load_and_prepare_data():
    """Load and preprocess Cookie Cats data."""
    try:
        df = load_cookie_cats_data()
        preprocessor = CookieCatsPreprocessor(test_size=0.2, random_state=42)
        df_processed, train_df, test_df = preprocessor.preprocess(df)

        control_data = train_df[train_df["version"] == "gate_30"]["retention_7"]
        treatment_data = train_df[train_df["version"] == "gate_40"]["retention_7"]

        return control_data, treatment_data, None
    except Exception as e:
        return None, None, str(e)


# Run analysis function
def run_bayesian_analysis(control_data, treatment_data, prior_config, rope_config, mcmc_config):
    """Run Bayesian A/B test analysis."""

    # Get prior
    prior_type = prior_config["type"]
    if prior_type == "uninformative":
        prior = PriorLibrary.uninformative()
    elif prior_type == "weakly_informative":
        prior = PriorLibrary.weakly_informative()
    elif prior_type == "mobile_game_default":
        prior = PriorLibrary.mobile_game_default()
    elif prior_type == "informative":
        prior = PriorLibrary.informative(
            expected_rate=prior_config["expected_rate"],
            confidence=prior_config["confidence"],
        )
    elif prior_type == "skeptical":
        prior = PriorLibrary.skeptical()
    elif prior_type == "optimistic":
        prior = PriorLibrary.optimistic()

    # Build model
    model = BayesianABTest(
        prior_alpha=prior.alpha,
        prior_beta=prior.beta,
        rope_lower=rope_config["lower"],
        rope_upper=rope_config["upper"],
    )

    # Fit model
    with st.spinner("🔄 Running MCMC sampling... This may take 2-3 minutes"):
        trace = model.fit(
            n_control=len(control_data),
            y_control=int(control_data.sum()),
            n_treatment=len(treatment_data),
            y_treatment=int(treatment_data.sum()),
            draws=mcmc_config["draws"],
            tune=mcmc_config["tune"],
            chains=mcmc_config["chains"],
            random_seed=42,
        )

    return model, trace, prior


# Main content
st.markdown(
    """
    Run a complete Bayesian A/B test analysis on the Cookie Cats dataset.
    Configure the parameters in the sidebar and click **Run Analysis**.
    """
)

# Load data
control_data, treatment_data, error = load_and_prepare_data()

if error:
    st.error(f"❌ {error}")
    st.info(
        """
    **To load the dataset:**
    1. Download from: https://www.kaggle.com/datasets/yufengsui/mobile-games-ab-testing
    2. Place `cookie_cats.csv` in: `data/raw/`
    3. Refresh this page
    """
    )
    st.stop()

# Show data summary
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Control Group", f"{len(control_data):,}")

with col2:
    st.metric("Control Retention", f"{control_data.mean():.2%}")

with col3:
    st.metric("Treatment Group", f"{len(treatment_data):,}")

with col4:
    st.metric("Treatment Retention", f"{treatment_data.mean():.2%}")

st.markdown("---")

# Run analysis
if run_analysis:
    # Prepare configuration
    prior_config = {
        "type": prior_options[selected_prior_name],
        "expected_rate": expected_rate,
        "confidence": confidence,
    }
    rope_config = {"lower": rope_lower, "upper": rope_upper}
    mcmc_config = {"draws": draws, "tune": tune, "chains": chains}

    # Run analysis
    model, trace, prior = run_bayesian_analysis(
        control_data, treatment_data, prior_config, rope_config, mcmc_config
    )

    st.success("✅ Analysis completed successfully!")

    # Store in session state
    st.session_state["trace"] = trace
    st.session_state["model"] = model
    st.session_state["prior"] = prior
    st.session_state["control_data"] = control_data
    st.session_state["treatment_data"] = treatment_data

# Display results if available
if "trace" in st.session_state:
    trace = st.session_state["trace"]
    model = st.session_state["model"]
    prior = st.session_state["prior"]
    control_data = st.session_state["control_data"]
    treatment_data = st.session_state["treatment_data"]

    st.markdown("## 📊 Results")

    # Tabs for different views
    tab1, tab2, tab3, tab4 = st.tabs(
        ["📈 Posterior Distributions", "🎲 Effect Size", "📋 Summary Report", "🔍 Detailed Statistics"]
    )

    with tab1:
        st.markdown("### Posterior Distributions of Conversion Rates")
        st.markdown(
            """
        These plots show the posterior distributions for the control and treatment groups.
        The overlap indicates uncertainty in which variant is better.
        """
        )

        fig = plot_posterior_distributions(trace)
        st.pyplot(fig)
        plt.close()

        st.info(
            "💡 **Interpretation:** Narrower distributions indicate more certainty. "
            "Less overlap suggests a clearer difference between variants."
        )

    with tab2:
        st.markdown("### Effect Size Distribution")
        st.markdown(
            """
        The effect size (delta) represents the difference between treatment and control.
        Positive values mean treatment is better; negative means control is better.
        """
        )

        fig = plot_effect_size_distribution(trace, rope_lower=rope_lower, rope_upper=rope_upper)
        st.pyplot(fig)
        plt.close()

        # Calculate key probabilities
        delta_samples = trace.posterior["delta"].values.flatten()
        prob_positive = np.mean(delta_samples > 0)
        prob_in_rope = np.mean((delta_samples >= rope_lower) & (delta_samples <= rope_upper))
        prob_negative = np.mean(delta_samples < 0)

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("P(Treatment > Control)", f"{prob_positive:.2%}")

        with col2:
            st.metric("P(Practically Zero)", f"{prob_in_rope:.2%}")

        with col3:
            st.metric("P(Control > Treatment)", f"{prob_negative:.2%}")

        st.info(
            f"💡 **ROPE:** The gray region (±{rope_percent}%) shows where differences are considered negligible."
        )

    with tab3:
        st.markdown("### Complete Summary Report")

        fig = create_summary_report_figure(trace, control_data, treatment_data)
        st.pyplot(fig)
        plt.close()

        st.markdown(
            """
        **This report includes:**
        - Posterior distributions for both groups
        - Effect size distribution with ROPE
        - Comprehensive statistics table
        - Decision recommendation
        """
        )

    with tab4:
        st.markdown("### Detailed Statistics")

        # Get posterior summary
        summary = model.get_posterior_summary()

        # Display in formatted tables
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("#### Control Group (gate_30)")
            control_stats = pd.DataFrame(
                {
                    "Metric": ["Mean", "Std Dev", "HDI 2.5%", "HDI 97.5%"],
                    "Value": [
                        f"{summary['p_control']['mean']:.4f}",
                        f"{summary['p_control']['std']:.4f}",
                        f"{summary['p_control']['hdi_2.5%']:.4f}",
                        f"{summary['p_control']['hdi_97.5%']:.4f}",
                    ],
                }
            )
            st.dataframe(control_stats, use_container_width=True, hide_index=True)

        with col2:
            st.markdown("#### Treatment Group (gate_40)")
            treatment_stats = pd.DataFrame(
                {
                    "Metric": ["Mean", "Std Dev", "HDI 2.5%", "HDI 97.5%"],
                    "Value": [
                        f"{summary['p_treatment']['mean']:.4f}",
                        f"{summary['p_treatment']['std']:.4f}",
                        f"{summary['p_treatment']['hdi_2.5%']:.4f}",
                        f"{summary['p_treatment']['hdi_97.5%']:.4f}",
                    ],
                }
            )
            st.dataframe(treatment_stats, use_container_width=True, hide_index=True)

        st.markdown("#### Effect Size (Δ = Treatment - Control)")
        effect_stats = pd.DataFrame(
            {
                "Metric": ["Mean", "Std Dev", "HDI 2.5%", "HDI 97.5%"],
                "Value": [
                    f"{summary['delta']['mean']:.4f}",
                    f"{summary['delta']['std']:.4f}",
                    f"{summary['delta']['hdi_2.5%']:.4f}",
                    f"{summary['delta']['hdi_97.5%']:.4f}",
                ],
            }
        )
        st.dataframe(effect_stats, use_container_width=True, hide_index=True)

        st.markdown("#### Relative Uplift")
        uplift_stats = pd.DataFrame(
            {
                "Metric": ["Mean", "Std Dev", "HDI 2.5%", "HDI 97.5%"],
                "Value": [
                    f"{summary['relative_uplift']['mean']:.2%}",
                    f"{summary['relative_uplift']['std']:.2%}",
                    f"{summary['relative_uplift']['hdi_2.5%']:.2%}",
                    f"{summary['relative_uplift']['hdi_97.5%']:.2%}",
                ],
            }
        )
        st.dataframe(uplift_stats, use_container_width=True, hide_index=True)

        st.markdown("---")

        # Decision
        st.markdown("### 🎯 Decision")
        decision = model.get_decision(threshold=decision_threshold)

        decision_colors = {
            "treatment_better": "success",
            "control_better": "info",
            "inconclusive": "warning",
            "equivalent": "secondary",
        }

        decision_color = decision_colors.get(decision["decision"], "info")

        if decision_color == "success":
            st.success(f"**Decision:** {decision['decision'].upper().replace('_', ' ')}")
        elif decision_color == "info":
            st.info(f"**Decision:** {decision['decision'].upper().replace('_', ' ')}")
        elif decision_color == "warning":
            st.warning(f"**Decision:** {decision['decision'].upper().replace('_', ' ')}")
        else:
            st.error(f"**Decision:** {decision['decision'].upper().replace('_', ' ')}")

        st.markdown(f"**Recommendation:**")
        st.write(decision["recommendation"])

        # Prior information
        st.markdown("---")
        st.markdown("### 📚 Prior Used")
        st.code(str(prior))

else:
    st.info("👈 Configure parameters in the sidebar and click **Run Analysis** to begin!")

st.markdown("---")
st.caption(
    "💡 **Tip:** Try different priors and see how they affect the results. "
    "Bayesian analysis naturally incorporates prior beliefs!"
)
