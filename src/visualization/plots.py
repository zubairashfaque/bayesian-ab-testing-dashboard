"""
Visualization functions for Bayesian A/B testing.
Creates publication-quality plots using ArviZ, Matplotlib, and Plotly.
"""

import logging
from typing import List, Optional, Tuple

import arviz as az
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import seaborn as sns
from scipy import stats

logger = logging.getLogger(__name__)

# Set plot style
sns.set_style("whitegrid")
plt.rcParams["figure.figsize"] = (12, 6)
plt.rcParams["font.size"] = 11


def plot_prior_distributions(
    prior_alpha: float,
    prior_beta: float,
    ax: Optional[plt.Axes] = None,
    title: str = "Prior Distribution",
) -> plt.Figure:
    """
    Plot Beta prior distribution.

    Args:
        prior_alpha: Alpha parameter.
        prior_beta: Beta parameter.
        ax: Matplotlib axes (creates new if None).
        title: Plot title.

    Returns:
        Matplotlib figure.
    """
    if ax is None:
        fig, ax = plt.subplots(figsize=(10, 5))
    else:
        fig = ax.get_figure()

    x = np.linspace(0, 1, 1000)
    y = stats.beta.pdf(x, prior_alpha, prior_beta)

    ax.plot(x, y, linewidth=2, label=f"Beta({prior_alpha}, {prior_beta})")
    ax.fill_between(x, y, alpha=0.3)

    # Add statistics
    mean = prior_alpha / (prior_alpha + prior_beta)
    mode = (
        (prior_alpha - 1) / (prior_alpha + prior_beta - 2)
        if prior_alpha > 1 and prior_beta > 1
        else np.nan
    )

    ax.axvline(mean, color="red", linestyle="--", label=f"Mean: {mean:.3f}")
    if not np.isnan(mode):
        ax.axvline(mode, color="orange", linestyle=":", label=f"Mode: {mode:.3f}")

    ax.set_xlabel("Conversion Rate")
    ax.set_ylabel("Probability Density")
    ax.set_title(title)
    ax.legend()
    ax.grid(True, alpha=0.3)

    return fig


def plot_posterior_distributions(
    trace: az.InferenceData,
    var_names: List[str] = ["p_control", "p_treatment"],
    figsize: Tuple[int, int] = (12, 6),
) -> plt.Figure:
    """
    Plot posterior distributions using ArviZ.

    Args:
        trace: ArviZ InferenceData object.
        var_names: Variables to plot.
        figsize: Figure size.

    Returns:
        Matplotlib figure.
    """
    fig = az.plot_posterior(
        trace,
        var_names=var_names,
        hdi_prob=0.95,
        point_estimate="mean",
        figsize=figsize,
        textsize=12,
    )

    plt.tight_layout()
    return fig.flatten()[0].get_figure()


def plot_trace(
    trace: az.InferenceData,
    var_names: List[str] = ["p_control", "p_treatment", "delta"],
    figsize: Tuple[int, int] = (12, 8),
) -> plt.Figure:
    """
    Plot MCMC trace plots for convergence diagnostics.

    Args:
        trace: ArviZ InferenceData object.
        var_names: Variables to plot.
        figsize: Figure size.

    Returns:
        Matplotlib figure.
    """
    fig = az.plot_trace(
        trace,
        var_names=var_names,
        figsize=figsize,
        compact=True,
    )

    plt.tight_layout()
    return fig.flatten()[0].get_figure()


def plot_forest(
    trace: az.InferenceData,
    var_names: List[str] = ["p_control", "p_treatment", "delta"],
    figsize: Tuple[int, int] = (10, 6),
) -> plt.Figure:
    """
    Plot forest plot showing credible intervals.

    Args:
        trace: ArviZ InferenceData object.
        var_names: Variables to plot.
        figsize: Figure size.

    Returns:
        Matplotlib figure.
    """
    fig, ax = plt.subplots(figsize=figsize)

    az.plot_forest(
        trace,
        var_names=var_names,
        hdi_prob=0.95,
        combined=True,
        ax=ax,
    )

    plt.tight_layout()
    return fig


def plot_effect_size_distribution(
    trace: az.InferenceData,
    rope_lower: float = -0.01,
    rope_upper: float = 0.01,
    figsize: Tuple[int, int] = (12, 6),
) -> plt.Figure:
    """
    Plot effect size (delta) distribution with ROPE.

    Args:
        trace: ArviZ InferenceData object.
        rope_lower: Lower ROPE bound.
        rope_upper: Upper ROPE bound.
        figsize: Figure size.

    Returns:
        Matplotlib figure.
    """
    fig, ax = plt.subplots(figsize=figsize)

    delta_samples = trace.posterior["delta"].values.flatten()

    # Plot distribution
    ax.hist(delta_samples, bins=50, density=True, alpha=0.6, color="skyblue", edgecolor="black")

    # Overlay KDE
    from scipy.stats import gaussian_kde

    kde = gaussian_kde(delta_samples)
    x_range = np.linspace(delta_samples.min(), delta_samples.max(), 1000)
    ax.plot(x_range, kde(x_range), "b-", linewidth=2, label="KDE")

    # Add ROPE
    ax.axvspan(rope_lower, rope_upper, alpha=0.2, color="gray", label="ROPE")

    # Add reference line at zero
    ax.axvline(0, color="red", linestyle="--", linewidth=2, label="No effect")

    # Add mean and HDI
    mean_delta = np.mean(delta_samples)
    hdi = az.hdi(delta_samples, hdi_prob=0.95)

    ax.axvline(mean_delta, color="green", linestyle="-", linewidth=2, label=f"Mean: {mean_delta:.4f}")

    # Calculate probabilities
    prob_in_rope = np.mean((delta_samples >= rope_lower) & (delta_samples <= rope_upper))
    prob_positive = np.mean(delta_samples > 0)

    ax.set_xlabel("Effect Size (Treatment - Control)")
    ax.set_ylabel("Probability Density")
    ax.set_title(
        f"Effect Size Distribution\n"
        f"95% HDI: [{hdi[0]:.4f}, {hdi[1]:.4f}] | "
        f"P(δ > 0): {prob_positive:.2%} | "
        f"P(in ROPE): {prob_in_rope:.2%}"
    )
    ax.legend()
    ax.grid(True, alpha=0.3)

    plt.tight_layout()
    return fig


def plot_comparison_interactive(
    trace: az.InferenceData,
) -> go.Figure:
    """
    Create interactive Plotly comparison plot.

    Args:
        trace: ArviZ InferenceData object.

    Returns:
        Plotly figure.
    """
    p_control_samples = trace.posterior["p_control"].values.flatten()
    p_treatment_samples = trace.posterior["p_treatment"].values.flatten()

    fig = go.Figure()

    # Control distribution
    fig.add_trace(
        go.Histogram(
            x=p_control_samples,
            name="Control",
            opacity=0.6,
            nbinsx=50,
            histnorm="probability density",
            marker_color="blue",
        )
    )

    # Treatment distribution
    fig.add_trace(
        go.Histogram(
            x=p_treatment_samples,
            name="Treatment",
            opacity=0.6,
            nbinsx=50,
            histnorm="probability density",
            marker_color="red",
        )
    )

    fig.update_layout(
        title="Posterior Distributions: Control vs Treatment",
        xaxis_title="Conversion Rate",
        yaxis_title="Probability Density",
        barmode="overlay",
        hovermode="x unified",
        template="plotly_white",
        height=500,
    )

    return fig


def plot_credible_intervals(
    trace: az.InferenceData,
    credibility_levels: List[float] = [0.50, 0.80, 0.95],
    figsize: Tuple[int, int] = (10, 6),
) -> plt.Figure:
    """
    Plot multiple credible intervals for effect size.

    Args:
        trace: ArviZ InferenceData object.
        credibility_levels: List of credibility levels.
        figsize: Figure size.

    Returns:
        Matplotlib figure.
    """
    fig, ax = plt.subplots(figsize=figsize)

    delta_samples = trace.posterior["delta"].values.flatten()
    mean_delta = np.mean(delta_samples)

    colors = ["lightblue", "skyblue", "darkblue"]

    for i, level in enumerate(credibility_levels):
        hdi = az.hdi(delta_samples, hdi_prob=level)
        ax.barh(
            y=i,
            width=hdi[1] - hdi[0],
            left=hdi[0],
            height=0.5,
            color=colors[i],
            edgecolor="black",
            label=f"{level*100:.0f}% HDI",
        )

    ax.axvline(0, color="red", linestyle="--", linewidth=2, label="No effect")
    ax.axvline(mean_delta, color="green", linestyle="-", linewidth=2, label="Mean")

    ax.set_yticks(range(len(credibility_levels)))
    ax.set_yticklabels([f"{int(l*100)}%" for l in credibility_levels])
    ax.set_xlabel("Effect Size (Treatment - Control)")
    ax.set_title("Credible Intervals for Effect Size")
    ax.legend()
    ax.grid(True, alpha=0.3, axis="x")

    plt.tight_layout()
    return fig


def plot_posterior_predictive(
    trace: az.InferenceData,
    n_samples: int = 100,
    figsize: Tuple[int, int] = (12, 5),
) -> plt.Figure:
    """
    Plot posterior predictive distributions.

    Args:
        trace: ArviZ InferenceData object.
        n_samples: Number of samples to plot.
        figsize: Figure size.

    Returns:
        Matplotlib figure.
    """
    fig, axes = plt.subplots(1, 2, figsize=figsize)

    p_control_samples = trace.posterior["p_control"].values.flatten()
    p_treatment_samples = trace.posterior["p_treatment"].values.flatten()

    # Control predictive
    for _ in range(n_samples):
        p = np.random.choice(p_control_samples)
        pred = np.random.binomial(1, p, size=1000)
        axes[0].hist(pred.mean(), bins=50, alpha=0.02, color="blue")

    axes[0].set_xlabel("Predicted Conversion Rate")
    axes[0].set_ylabel("Frequency")
    axes[0].set_title("Posterior Predictive: Control")
    axes[0].grid(True, alpha=0.3)

    # Treatment predictive
    for _ in range(n_samples):
        p = np.random.choice(p_treatment_samples)
        pred = np.random.binomial(1, p, size=1000)
        axes[1].hist(pred.mean(), bins=50, alpha=0.02, color="red")

    axes[1].set_xlabel("Predicted Conversion Rate")
    axes[1].set_ylabel("Frequency")
    axes[1].set_title("Posterior Predictive: Treatment")
    axes[1].grid(True, alpha=0.3)

    plt.tight_layout()
    return fig


def create_summary_report_figure(
    trace: az.InferenceData,
    data_control: pd.Series,
    data_treatment: pd.Series,
    rope_lower: float = -0.01,
    rope_upper: float = 0.01,
) -> plt.Figure:
    """
    Create comprehensive summary report figure.

    Args:
        trace: ArviZ InferenceData object.
        data_control: Control group data.
        data_treatment: Treatment group data.
        rope_lower: Lower ROPE bound.
        rope_upper: Upper ROPE bound.

    Returns:
        Matplotlib figure with multiple subplots.
    """
    fig = plt.figure(figsize=(16, 10))
    gs = fig.add_gridspec(3, 2, hspace=0.3, wspace=0.3)

    # 1. Posterior distributions
    ax1 = fig.add_subplot(gs[0, :])
    p_control_samples = trace.posterior["p_control"].values.flatten()
    p_treatment_samples = trace.posterior["p_treatment"].values.flatten()

    ax1.hist(p_control_samples, bins=50, alpha=0.6, label="Control", density=True, color="blue")
    ax1.hist(p_treatment_samples, bins=50, alpha=0.6, label="Treatment", density=True, color="red")
    ax1.axvline(data_control.mean(), color="blue", linestyle="--", label="Control observed")
    ax1.axvline(data_treatment.mean(), color="red", linestyle="--", label="Treatment observed")
    ax1.set_xlabel("Conversion Rate")
    ax1.set_ylabel("Probability Density")
    ax1.set_title("Posterior Distributions")
    ax1.legend()
    ax1.grid(True, alpha=0.3)

    # 2. Effect size
    ax2 = fig.add_subplot(gs[1, 0])
    delta_samples = trace.posterior["delta"].values.flatten()
    ax2.hist(delta_samples, bins=50, alpha=0.7, color="green", edgecolor="black")
    ax2.axvline(0, color="red", linestyle="--", linewidth=2)
    ax2.axvspan(rope_lower, rope_upper, alpha=0.2, color="gray")
    ax2.set_xlabel("Effect Size (δ)")
    ax2.set_ylabel("Frequency")
    ax2.set_title("Effect Size Distribution")
    ax2.grid(True, alpha=0.3)

    # 3. Probability B better
    ax3 = fig.add_subplot(gs[1, 1])
    prob_b_better = np.mean(p_treatment_samples > p_control_samples)
    colors = ["red" if prob_b_better < 0.5 else "green"]
    ax3.bar(["P(Treatment > Control)"], [prob_b_better], color=colors, alpha=0.7, edgecolor="black")
    ax3.axhline(0.5, color="gray", linestyle="--")
    ax3.set_ylim([0, 1])
    ax3.set_ylabel("Probability")
    ax3.set_title(f"Probability Treatment is Better: {prob_b_better:.2%}")
    ax3.grid(True, alpha=0.3, axis="y")

    # 4. Summary statistics table
    ax4 = fig.add_subplot(gs[2, :])
    ax4.axis("off")

    summary_data = [
        ["Metric", "Control", "Treatment", "Difference"],
        ["Sample Size", f"{len(data_control)}", f"{len(data_treatment)}", "-"],
        ["Observed Rate", f"{data_control.mean():.4f}", f"{data_treatment.mean():.4f}", f"{data_treatment.mean() - data_control.mean():.4f}"],
        ["Posterior Mean", f"{np.mean(p_control_samples):.4f}", f"{np.mean(p_treatment_samples):.4f}", f"{np.mean(delta_samples):.4f}"],
        ["95% HDI", f"[{np.percentile(p_control_samples, 2.5):.4f}, {np.percentile(p_control_samples, 97.5):.4f}]",
         f"[{np.percentile(p_treatment_samples, 2.5):.4f}, {np.percentile(p_treatment_samples, 97.5):.4f}]",
         f"[{np.percentile(delta_samples, 2.5):.4f}, {np.percentile(delta_samples, 97.5):.4f}]"],
    ]

    table = ax4.table(cellText=summary_data, cellLoc="center", loc="center", colWidths=[0.2, 0.25, 0.25, 0.25])
    table.auto_set_font_size(False)
    table.set_fontsize(10)
    table.scale(1, 2)

    # Style header row
    for i in range(4):
        table[(0, i)].set_facecolor("#4CAF50")
        table[(0, i)].set_text_props(weight="bold", color="white")

    fig.suptitle("Bayesian A/B Test Summary Report", fontsize=16, fontweight="bold")

    return fig
