"""
Learn Bayesian Page - Educational content about Bayesian A/B testing.
"""

import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy import stats

st.set_page_config(page_title="Learn Bayesian", page_icon="📖", layout="wide")

st.title("📖 Understanding Bayesian A/B Testing")
st.markdown("---")

# Navigation tabs
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "🎯 Why Bayesian?",
    "📊 Key Concepts",
    "🔢 The Math",
    "⚖️ vs Frequentist",
    "💡 Interpretation Guide"
])

with tab1:
    st.header("Why Choose Bayesian A/B Testing?")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown(
            """
        ### ✅ Advantages

        **1. Intuitive Interpretation**
        - "95% probability that B is better than A"
        - Direct probability statements
        - Natural language explanations

        **2. No P-Value Confusion**
        - No "p < 0.05" threshold magic
        - No multiple testing penalties
        - Can peek at results anytime

        **3. Incorporate Prior Knowledge**
        - Use historical data
        - Industry benchmarks
        - Domain expertise

        **4. Complete Information**
        - Full posterior distribution
        - Uncertainty quantification
        - Effect size estimates

        **5. Flexible Decision Making**
        - Define practical significance (ROPE)
        - Risk-based decisions
        - Cost-benefit analysis

        **6. Works with Small Samples**
        - Regularization through priors
        - More stable estimates
        - Better for early stopping
        """
        )

    with col2:
        st.markdown(
            """
        ### ⚠️ Considerations

        **1. Computational Cost**
        - MCMC sampling takes time
        - More complex than t-tests
        - Requires more resources

        **2. Prior Selection**
        - Must choose reasonable priors
        - Document assumptions
        - Sensitivity analysis recommended

        **3. Learning Curve**
        - Requires understanding of concepts
        - Interpretation needs training
        - More complex explanations to stakeholders

        **4. Software Requirements**
        - Specialized libraries (PyMC, Stan)
        - More setup than basic stats
        - Debugging can be tricky

        ### 🎯 Best Use Cases

        - **Continuous monitoring** of metrics
        - **Small to medium** sample sizes
        - Need to **incorporate prior** information
        - Want **probability** statements
        - **Sequential testing** requirements
        - **Cost/risk-sensitive** decisions
        """
        )

    st.markdown("---")

    st.subheader("Real-World Example: Cookie Cats")

    st.markdown(
        """
    **Scenario:** Mobile game wants to test moving the first gate from level 30 to level 40.

    **Frequentist Approach:**
    - "p-value = 0.03, reject null hypothesis"
    - ❌ What does this actually mean for the business?
    - ❌ Can we peek at results during the test?
    - ❌ How do we incorporate that typical retention is ~18%?

    **Bayesian Approach:**
    - "96% probability that gate_40 is better than gate_30"
    - ✅ Clear business interpretation
    - ✅ Can monitor anytime without penalties
    - ✅ Start with prior centered at 18% retention
    - ✅ "Expected improvement is 2.1% with 95% CI [0.5%, 3.8%]"
    """
    )

with tab2:
    st.header("Key Bayesian Concepts")

    concept_tabs = st.tabs([
        "Prior",
        "Likelihood",
        "Posterior",
        "HDI",
        "ROPE",
        "MCMC"
    ])

    with concept_tabs[0]:  # Prior
        st.subheader("📚 Prior Distribution")

        st.markdown(
            """
        The prior represents your beliefs about the parameter **before** seeing the data.

        **In A/B Testing:**
        - What do you think the conversion rate is before the experiment?
        - Beta distribution: Beta(α, β)
        - α = "success count", β = "failure count"

        **Example:** If you've seen 18 conversions out of 100 users historically:
        - Prior: Beta(18, 82)
        - Mean: 18/(18+82) = 0.18 (18%)
        """
        )

        # Interactive prior visualization
        col1, col2 = st.columns([1, 2])

        with col1:
            st.markdown("**Try different priors:**")
            prior_alpha = st.slider("α (successes)", 1, 50, 9, key="prior_alpha")
            prior_beta = st.slider("β (failures)", 1, 200, 41, key="prior_beta")

            prior_mean = prior_alpha / (prior_alpha + prior_beta)
            st.metric("Prior Mean", f"{prior_mean:.2%}")
            st.metric("Effective Sample Size", f"{prior_alpha + prior_beta}")

        with col2:
            fig, ax = plt.subplots(figsize=(8, 5))
            x = np.linspace(0, 1, 1000)
            y = stats.beta.pdf(x, prior_alpha, prior_beta)

            ax.fill_between(x, y, alpha=0.3, color="blue")
            ax.plot(x, y, color="blue", linewidth=2)
            ax.axvline(prior_mean, color="red", linestyle="--", label=f"Mean: {prior_mean:.2%}")

            ax.set_xlabel("Conversion Rate")
            ax.set_ylabel("Density")
            ax.set_title(f"Prior Distribution: Beta({prior_alpha}, {prior_beta})")
            ax.legend()
            ax.grid(alpha=0.3)

            st.pyplot(fig)
            plt.close()

    with concept_tabs[1]:  # Likelihood
        st.subheader("🎲 Likelihood")

        st.markdown(
            """
        The likelihood represents how probable the **observed data** is for each parameter value.

        **In A/B Testing:**
        - Binomial distribution: how many successes out of n trials
        - Given a conversion rate p, how likely is our data?
        - Formula: P(data | parameter)

        **Example:** Observed 12 conversions out of 100 users:
        - Likelihood: Binomial(n=100, k=12)
        - Most likely p ≈ 0.12 (12%)
        """
        )

        st.code(
            """
# Likelihood Example
n_trials = 100
n_successes = 12

# For a given conversion rate p:
from scipy.stats import binom
p = 0.12
likelihood = binom.pmf(n_successes, n_trials, p)
# likelihood tells us: how likely is 12/100 if true rate is 12%
            """,
            language="python",
        )

    with concept_tabs[2]:  # Posterior
        st.subheader("🎯 Posterior Distribution")

        st.markdown(
            """
        The posterior combines prior beliefs with observed data.

        **Bayes' Theorem:**
        ```
        Posterior ∝ Likelihood × Prior
        P(θ|data) ∝ P(data|θ) × P(θ)
        ```

        **Interpretation:**
        - Your updated belief after seeing the data
        - Combines what you knew + what you learned
        - The "answer" to your inference question

        **Beta-Binomial Conjugacy:**
        - Prior: Beta(α, β)
        - Data: k successes out of n trials
        - Posterior: Beta(α + k, β + n - k)
        - Beautiful closed form! ✨
        """
        )

        # Interactive posterior demo
        st.markdown("**Interactive Posterior Update:**")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.markdown("**Prior:**")
            post_alpha_prior = st.number_input("α (prior)", 1, 100, 9, key="post_alpha_prior")
            post_beta_prior = st.number_input("β (prior)", 1, 200, 41, key="post_beta_prior")

        with col2:
            st.markdown("**Observed Data:**")
            n_trials = st.number_input("Trials (n)", 10, 10000, 1000, key="post_n")
            n_success = st.number_input("Successes (k)", 0, int(n_trials), 120, key="post_k")

        with col3:
            st.markdown("**Posterior:**")
            post_alpha = post_alpha_prior + n_success
            post_beta = post_beta_prior + (n_trials - n_success)
            st.metric("α (posterior)", f"{post_alpha}")
            st.metric("β (posterior)", f"{post_beta}")

        # Visualization
        fig, ax = plt.subplots(figsize=(10, 5))
        x = np.linspace(0, 1, 1000)

        prior_y = stats.beta.pdf(x, post_alpha_prior, post_beta_prior)
        posterior_y = stats.beta.pdf(x, post_alpha, post_beta)

        ax.plot(x, prior_y, label="Prior", color="blue", linewidth=2, alpha=0.6)
        ax.plot(x, posterior_y, label="Posterior", color="red", linewidth=2)

        prior_mean = post_alpha_prior / (post_alpha_prior + post_beta_prior)
        posterior_mean = post_alpha / (post_alpha + post_beta)

        ax.axvline(prior_mean, color="blue", linestyle="--", alpha=0.6)
        ax.axvline(posterior_mean, color="red", linestyle="--")

        ax.set_xlabel("Conversion Rate")
        ax.set_ylabel("Density")
        ax.set_title("Prior → Posterior Update")
        ax.legend()
        ax.grid(alpha=0.3)

        st.pyplot(fig)
        plt.close()

        st.info(
            f"💡 **Interpretation:** Started believing rate was {prior_mean:.2%}, "
            f"after seeing {n_success}/{n_trials} successes, now believe it's {posterior_mean:.2%}"
        )

    with concept_tabs[3]:  # HDI
        st.subheader("📏 Highest Density Interval (HDI)")

        st.markdown(
            """
        HDI is the Bayesian equivalent of a confidence interval.

        **95% HDI means:**
        - 95% of the posterior distribution is within this interval
        - Shortest interval containing 95% probability mass
        - All points inside have higher probability than outside

        **Interpretation:**
        - "95% probability the true value is between X and Y"
        - Direct probability statement (unlike frequentist CI!)
        - Natural and intuitive

        **Example:**
        - 95% HDI: [0.15, 0.21]
        - "There's a 95% probability the true conversion rate is between 15% and 21%"
        """
        )

        # HDI visualization
        st.markdown("**HDI Visualization:**")

        hdi_alpha = st.slider("Credibility Level", 0.5, 0.99, 0.95, 0.01, key="hdi_level")

        # Sample posterior
        alpha_hdi = 120
        beta_hdi = 880

        samples = np.random.beta(alpha_hdi, beta_hdi, 10000)

        from scipy.stats import scoreatpercentile

        lower = scoreatpercentile(samples, (1 - hdi_alpha) / 2 * 100)
        upper = scoreatpercentile(samples, (1 + hdi_alpha) / 2 * 100)

        fig, ax = plt.subplots(figsize=(10, 5))

        ax.hist(samples, bins=50, density=True, alpha=0.5, color="gray", label="Posterior samples")

        x = np.linspace(0, 1, 1000)
        y = stats.beta.pdf(x, alpha_hdi, beta_hdi)
        ax.plot(x, y, color="black", linewidth=2, label="Posterior distribution")

        # Shade HDI
        x_hdi = x[(x >= lower) & (x <= upper)]
        y_hdi = stats.beta.pdf(x_hdi, alpha_hdi, beta_hdi)
        ax.fill_between(x_hdi, y_hdi, alpha=0.4, color="red", label=f"{hdi_alpha:.0%} HDI")

        ax.axvline(lower, color="red", linestyle="--", label=f"Lower: {lower:.3f}")
        ax.axvline(upper, color="red", linestyle="--", label=f"Upper: {upper:.3f}")

        ax.set_xlabel("Conversion Rate")
        ax.set_ylabel("Density")
        ax.set_title(f"{hdi_alpha:.0%} Highest Density Interval")
        ax.legend()
        ax.grid(alpha=0.3)

        st.pyplot(fig)
        plt.close()

    with concept_tabs[4]:  # ROPE
        st.subheader("🎯 Region of Practical Equivalence (ROPE)")

        st.markdown(
            """
        ROPE defines a range of effect sizes that are **practically zero**.

        **Why ROPE?**
        - Statistical significance ≠ practical significance
        - A 0.1% improvement might be "significant" but meaningless
        - ROPE helps make business-relevant decisions

        **How it works:**
        - Define acceptable "no difference" range (e.g., ±1%)
        - Calculate P(effect in ROPE)
        - If high, variants are practically equivalent

        **Example:**
        - ROPE: [-0.01, 0.01] (±1 percentage point)
        - If 90% of effect size distribution is in ROPE
        - → Conclusion: "No meaningful difference"

        **Decision Rules:**
        - P(effect > ROPE) > 95%: Treatment is better
        - P(effect < -ROPE) > 95%: Control is better
        - P(effect in ROPE) > 95%: Practically equivalent
        - Otherwise: Inconclusive (collect more data)
        """
        )

        # ROPE visualization
        st.markdown("**ROPE Visualization:**")

        rope_width = st.slider("ROPE Width (±%)", 0.5, 5.0, 1.0, 0.1, key="rope_width")

        rope_lower = -rope_width / 100
        rope_upper = rope_width / 100

        # Simulate effect size distribution
        effect_samples = np.random.normal(0.015, 0.008, 10000)

        prob_in_rope = np.mean((effect_samples >= rope_lower) & (effect_samples <= rope_upper))
        prob_positive = np.mean(effect_samples > rope_upper)
        prob_negative = np.mean(effect_samples < rope_lower)

        fig, ax = plt.subplots(figsize=(10, 5))

        ax.hist(effect_samples, bins=50, density=True, alpha=0.5, color="gray")

        # Shade ROPE
        ax.axvspan(rope_lower, rope_upper, alpha=0.3, color="yellow", label="ROPE")
        ax.axvline(0, color="black", linestyle="--", alpha=0.5, label="Zero effect")

        ax.set_xlabel("Effect Size (Treatment - Control)")
        ax.set_ylabel("Density")
        ax.set_title("Effect Size Distribution with ROPE")
        ax.legend()
        ax.grid(alpha=0.3)

        st.pyplot(fig)
        plt.close()

        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("P(Effect > ROPE)", f"{prob_positive:.2%}")
        with col2:
            st.metric("P(Effect in ROPE)", f"{prob_in_rope:.2%}")
        with col3:
            st.metric("P(Effect < -ROPE)", f"{prob_negative:.2%}")

    with concept_tabs[5]:  # MCMC
        st.subheader("🔄 Markov Chain Monte Carlo (MCMC)")

        st.markdown(
            """
        MCMC is a method for sampling from complex posterior distributions.

        **Why MCMC?**
        - Most posteriors don't have closed-form solutions
        - Can't compute directly
        - MCMC generates samples that represent the posterior

        **How it works:**
        1. Start at random parameter value
        2. Propose new value nearby
        3. Accept/reject based on posterior probability
        4. Repeat thousands of times
        5. Samples approximate true posterior

        **NUTS Sampler:**
        - No-U-Turn Sampler (used by PyMC)
        - Advanced MCMC algorithm
        - Self-tuning, efficient
        - Works well for complex models

        **Key Concepts:**
        - **Chains:** Multiple independent MCMC runs
        - **Draws:** Number of samples per chain
        - **Tuning:** Warmup period (discarded)
        - **Convergence:** R̂ (R-hat) should be ≈ 1.0

        **Practical Tips:**
        - Use 4 chains minimum
        - 2000 draws after tuning is usually enough
        - Check R̂ < 1.01 for all parameters
        - Check effective sample size (ESS) > 400
        """
        )

        st.code(
            """
# MCMC Sampling Example
import pymc as pm

with pm.Model() as model:
    # Define priors
    p_control = pm.Beta("p_control", alpha=1, beta=1)
    p_treatment = pm.Beta("p_treatment", alpha=1, beta=1)

    # Define likelihood
    y_control = pm.Binomial("y_control", n=1000, p=p_control, observed=100)
    y_treatment = pm.Binomial("y_treatment", n=1000, p=p_treatment, observed=120)

    # Sample posterior using NUTS
    trace = pm.sample(
        draws=2000,      # Samples per chain
        tune=1000,       # Tuning/warmup samples (discarded)
        chains=4,        # Number of chains
        random_seed=42
    )

# trace now contains 8000 posterior samples (2000 × 4 chains)
            """,
            language="python",
        )

with tab3:
    st.header("The Mathematical Foundation")

    st.markdown(
        """
    ## Bayes' Theorem

    The core of Bayesian inference:

    $$
    P(\\theta | \\text{data}) = \\frac{P(\\text{data} | \\theta) \\times P(\\theta)}{P(\\text{data})}
    $$

    Where:
    - **P(θ | data)**: Posterior - what we want to know
    - **P(data | θ)**: Likelihood - how likely is our data for this θ
    - **P(θ)**: Prior - what we believed before
    - **P(data)**: Evidence - normalization constant

    **Simplified:**
    $$
    \\text{Posterior} \\propto \\text{Likelihood} \\times \\text{Prior}
    $$

    ---

    ## Beta-Binomial Model

    **Prior Distribution:**
    $$
    p \\sim \\text{Beta}(\\alpha, \\beta)
    $$

    PDF:
    $$
    f(p; \\alpha, \\beta) = \\frac{p^{\\alpha-1}(1-p)^{\\beta-1}}{B(\\alpha, \\beta)}
    $$

    **Likelihood:**
    $$
    k \\sim \\text{Binomial}(n, p)
    $$

    PMF:
    $$
    P(k | n, p) = \\binom{n}{k} p^k (1-p)^{n-k}
    $$

    **Posterior (Conjugate!):**
    $$
    p | k \\sim \\text{Beta}(\\alpha + k, \\beta + n - k)
    $$

    ---

    ## Effect Size

    For two groups A and B:

    $$
    \\Delta = p_B - p_A
    $$

    **Relative Uplift:**
    $$
    \\text{Relative Uplift} = \\frac{p_B - p_A}{p_A} \\times 100\\%
    $$

    **Probability B is Better:**
    $$
    P(p_B > p_A) = P(\\Delta > 0)
    $$

    Estimated from MCMC samples:
    $$
    P(p_B > p_A) \\approx \\frac{1}{N} \\sum_{i=1}^{N} \\mathbb{1}(p_B^{(i)} > p_A^{(i)})
    $$

    ---

    ## Highest Density Interval (HDI)

    For credibility level α (e.g., 0.95):

    $$
    \\text{HDI}_{\\alpha} = [L, U] \\text{ such that } P(L \\leq \\theta \\leq U) = \\alpha
    $$

    And for all x inside, y outside:
    $$
    f(x) \\geq f(y)
    $$

    (Shortest interval containing α probability mass)

    ---

    ## Region of Practical Equivalence (ROPE)

    Define practical equivalence range:
    $$
    \\text{ROPE} = [\\epsilon_L, \\epsilon_U]
    $$

    **Decision Rules:**

    1. If $P(\\Delta > \\epsilon_U) > \\tau$: Treatment is better
    2. If $P(\\Delta < \\epsilon_L) > \\tau$: Control is better
    3. If $P(\\epsilon_L \\leq \\Delta \\leq \\epsilon_U) > \\tau$: Equivalent
    4. Otherwise: Inconclusive

    Where τ is decision threshold (e.g., 0.95)
    """
    )

with tab4:
    st.header("Bayesian vs Frequentist A/B Testing")

    comparison_df = pd.DataFrame(
        {
            "Aspect": [
                "Interpretation",
                "Null Hypothesis",
                "P-values",
                "Confidence Intervals",
                "Prior Knowledge",
                "Stopping Rules",
                "Multiple Testing",
                "Small Samples",
                "Computational Cost",
                "Learning Curve",
            ],
            "Frequentist": [
                "\"If we repeated this experiment many times...\"",
                "Test if difference = 0",
                "P(data | H₀ is true)",
                "\"95% of such intervals contain true value\"",
                "Cannot incorporate",
                "Must define before experiment",
                "Requires corrections (Bonferroni, etc.)",
                "May have low power",
                "Very fast (t-test, chi-square)",
                "Lower - more familiar",
            ],
            "Bayesian": [
                "\"Given this data, probability is...\"",
                "Calculate P(treatment > control)",
                "No p-values!",
                "\"95% probability true value is in interval\"",
                "Naturally incorporates via priors",
                "Can peek anytime",
                "No corrections needed",
                "Regularized by prior",
                "Slower (MCMC sampling)",
                "Higher - new concepts",
            ],
        }
    )

    st.dataframe(comparison_df, use_container_width=True, hide_index=True)

    st.markdown("---")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown(
            """
        ### When to Use Frequentist

        - ✅ Very large sample sizes
        - ✅ Simple A/B test, run once
        - ✅ No prior information available
        - ✅ Team familiar with p-values
        - ✅ Need fast computation
        - ✅ Regulatory requirements
        """
        )

    with col2:
        st.markdown(
            """
        ### When to Use Bayesian

        - ✅ Need probability statements
        - ✅ Have prior information
        - ✅ Sequential testing/monitoring
        - ✅ Small to medium samples
        - ✅ Multiple metrics to track
        - ✅ Cost-sensitive decisions
        """
        )

with tab5:
    st.header("How to Interpret Bayesian Results")

    st.markdown("## Step-by-Step Interpretation Guide")

    with st.expander("1️⃣ Posterior Distributions", expanded=True):
        st.markdown(
            """
        **What you see:** Bell-shaped curves for control and treatment groups

        **How to interpret:**
        - **Center (mean):** Best estimate of conversion rate
        - **Width (std dev):** Uncertainty in the estimate
        - **Overlap:** More overlap = less certain about which is better
        - **Separation:** Clear separation = strong evidence for difference

        **Example:**
        - Control: Mean 0.18, 95% HDI [0.17, 0.19]
        - Treatment: Mean 0.20, 95% HDI [0.19, 0.21]
        - Interpretation: "Treatment likely has 20% conversion rate, control likely 18%"
        """
        )

    with st.expander("2️⃣ Effect Size Distribution"):
        st.markdown(
            """
        **What you see:** Distribution of (Treatment - Control)

        **How to interpret:**
        - **Mean:** Expected difference
        - **Sign:** Positive = treatment better, negative = control better
        - **Width:** Uncertainty in effect size
        - **Position relative to ROPE:** Shows practical significance

        **Example:**
        - Mean effect: 0.02 (2 percentage points)
        - 95% HDI: [0.005, 0.035]
        - P(effect > 0) = 97%
        - Interpretation: "Treatment likely improves conversion by 2%, with 97% confidence it's better"
        """
        )

    with st.expander("3️⃣ Probability Metrics"):
        st.markdown(
            """
        **P(Treatment > Control):**
        - Direct answer to "What's the probability B beats A?"
        - 50%: Equally likely
        - 95%: Very confident B is better
        - 99%: Extremely confident B is better

        **P(Effect in ROPE):**
        - Probability difference is practically zero
        - High value: Variants are equivalent
        - Low value: Real difference exists

        **Example:**
        - P(B > A) = 96%
        - P(effect in ROPE) = 2%
        - Interpretation: "Very confident B is better AND the difference is meaningful"
        """
        )

    with st.expander("4️⃣ Highest Density Interval (HDI)"):
        st.markdown(
            """
        **What it shows:** Range of plausible values

        **How to interpret:**
        - 95% HDI: [0.15, 0.21]
        - "95% probability true rate is between 15% and 21%"

        **Width interpretation:**
        - Narrow: Precise estimate (lots of data or strong prior)
        - Wide: Uncertain estimate (little data or weak prior)

        **Practical use:**
        - Check if HDI includes zero (for effect size)
        - If HDI of effect excludes ROPE: meaningful difference
        - If HDI contained in ROPE: likely equivalent
        """
        )

    with st.expander("5️⃣ Decision Recommendation"):
        st.markdown(
            """
        **Possible outcomes:**

        **"Treatment is Better"**
        - P(treatment > control) > threshold (e.g., 95%)
        - AND P(effect > ROPE) > threshold
        - Action: Deploy treatment variant

        **"Control is Better"**
        - P(control > treatment) > threshold
        - AND P(effect < -ROPE) > threshold
        - Action: Keep control variant

        **"Practically Equivalent"**
        - P(effect in ROPE) > threshold
        - Action: Choose based on other factors (cost, simplicity)

        **"Inconclusive"**
        - None of above conditions met
        - Action: Collect more data or lower threshold
        """
        )

    st.markdown("---")

    st.subheader("📝 Sample Report Template")

    st.info(
        """
    **A/B Test Results: Cookie Cats Gate Position**

    **Test Description:**
    - Control: Gate at level 30 (gate_30)
    - Treatment: Gate at level 40 (gate_40)
    - Metric: 7-day retention rate
    - Sample Size: 72,151 (train set)

    **Results:**
    - Control retention: 18.2% (95% HDI: 17.9% - 18.5%)
    - Treatment retention: 18.0% (95% HDI: 17.7% - 18.3%)
    - Effect size: -0.2% (95% HDI: -0.6% - 0.3%)
    - P(Treatment > Control): 23%

    **Decision:**
    - With 77% probability, Control performs better
    - Effect size is within ROPE (±1%)
    - **Recommendation:** Keep gate at level 30 (control)

    **Business Interpretation:**
    Moving the gate from level 30 to 40 shows no meaningful improvement in retention.
    There's even slight evidence it might hurt retention. Recommend staying with level 30.

    **Technical Details:**
    - Prior: Weakly Informative Beta(5.4, 24.6) centered at 18%
    - MCMC: 2000 draws × 4 chains, R̂ < 1.01 for all parameters
    - ROPE: ±1 percentage point
    """
    )

    st.markdown("---")

    st.subheader("⚠️ Common Pitfalls")

    st.warning(
        """
    **❌ Confusing posterior probability with p-value**
    - P(B > A) = 95% ≠ p-value = 0.05
    - They measure different things!

    **❌ Ignoring practical significance**
    - Statistical difference ≠ meaningful difference
    - Always use ROPE!

    **❌ Over-interpreting with weak priors**
    - With little data and weak priors, posteriors are uncertain
    - Wide HDI means you need more data

    **❌ Using inappropriate priors**
    - Don't use skeptical prior to "prove" your favorite variant
    - Document and justify prior choices

    **❌ Stopping too early**
    - Even Bayesian tests need reasonable sample sizes
    - Check convergence diagnostics (R̂, ESS)

    **❌ Not checking MCMC convergence**
    - Always check R̂ < 1.01
    - Check trace plots for pathologies
    - Ensure ESS > 400
    """
    )

st.markdown("---")
st.success(
    "💡 **Ready to try it?** Go to the 'Bayesian Analysis' page and run your first Bayesian A/B test!"
)
