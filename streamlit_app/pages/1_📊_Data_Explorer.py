"""
Data Explorer Page - Upload, view, and explore Cookie Cats dataset.
"""

import sys
from pathlib import Path

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

from data.loader import load_cookie_cats_data
from data.validator import CookieCatsValidator
from data.preprocessor import CookieCatsPreprocessor

st.set_page_config(page_title="Data Explorer", page_icon="📊", layout="wide")

st.title("📊 Data Explorer")
st.markdown("---")


# Load data
@st.cache_data
def load_data():
    """Load Cookie Cats dataset."""
    try:
        df = load_cookie_cats_data()
        return df, None
    except FileNotFoundError as e:
        return None, str(e)


# Main content
col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("Dataset Overview")

with col2:
    if st.button("🔄 Reload Data", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

df, error = load_data()

if error:
    st.error(f"❌ {error}")
    st.info(
        """
    **To load the dataset:**
    1. Download from: https://www.kaggle.com/datasets/yufengsui/mobile-games-ab-testing
    2. Place `cookie_cats.csv` in: `data/raw/`
    3. Click 'Reload Data' button
    """
    )
    st.stop()

# Display dataset info
st.success(f"✅ Successfully loaded **{len(df):,}** rows and **{len(df.columns)}** columns")

# Show raw data sample
with st.expander("📋 View Raw Data Sample", expanded=False):
    st.dataframe(df.head(100), use_container_width=True)

st.markdown("---")

# Dataset statistics
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Total Users", f"{len(df):,}")

with col2:
    st.metric("Control Group", f"{(df['version'] == 'gate_30').sum():,}")

with col3:
    st.metric("Treatment Group", f"{(df['version'] == 'gate_40').sum():,}")

with col4:
    retention_rate = df["retention_7"].mean()
    st.metric("7-Day Retention", f"{retention_rate:.2%}")

st.markdown("---")

# Visualizations
st.subheader("📈 Exploratory Data Analysis")

tab1, tab2, tab3, tab4 = st.tabs(
    ["Distribution Analysis", "Retention Comparison", "Engagement Analysis", "Data Quality"]
)

with tab1:
    st.markdown("### Distribution of Game Rounds")

    col1, col2 = st.columns(2)

    with col1:
        # Histogram of game rounds
        fig = px.histogram(
            df,
            x="sum_gamerounds",
            nbins=50,
            title="Distribution of Total Game Rounds",
            labels={"sum_gamerounds": "Total Game Rounds"},
            color_discrete_sequence=["#1f77b4"],
        )
        fig.update_layout(showlegend=False, height=400)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        # Box plot by version
        fig = px.box(
            df,
            x="version",
            y="sum_gamerounds",
            title="Game Rounds by Variant",
            labels={"version": "Variant", "sum_gamerounds": "Total Game Rounds"},
            color="version",
        )
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)

    # Statistics
    st.markdown("**Summary Statistics:**")
    stats = df.groupby("version")["sum_gamerounds"].describe()
    st.dataframe(stats, use_container_width=True)

with tab2:
    st.markdown("### Retention Rate Comparison")

    # Calculate retention rates
    retention_data = []
    for version in ["gate_30", "gate_40"]:
        version_df = df[df["version"] == version]
        retention_data.append(
            {
                "Variant": version,
                "1-Day Retention": version_df["retention_1"].mean(),
                "7-Day Retention": version_df["retention_7"].mean(),
                "Sample Size": len(version_df),
            }
        )

    retention_df = pd.DataFrame(retention_data)

    col1, col2 = st.columns(2)

    with col1:
        # Bar chart
        fig = go.Figure()
        fig.add_trace(
            go.Bar(
                name="1-Day Retention",
                x=retention_df["Variant"],
                y=retention_df["1-Day Retention"],
                marker_color="#1f77b4",
            )
        )
        fig.add_trace(
            go.Bar(
                name="7-Day Retention",
                x=retention_df["Variant"],
                y=retention_df["7-Day Retention"],
                marker_color="#ff7f0e",
            )
        )
        fig.update_layout(
            title="Retention Rates by Variant",
            yaxis_title="Retention Rate",
            barmode="group",
            height=400,
        )
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        # Metrics
        st.markdown("**Retention Metrics:**")
        for _, row in retention_df.iterrows():
            st.markdown(f"**{row['Variant']}**")
            st.metric("1-Day Retention", f"{row['1-Day Retention']:.2%}")
            st.metric("7-Day Retention", f"{row['7-Day Retention']:.2%}")
            st.metric("Sample Size", f"{row['Sample Size']:,}")
            st.markdown("---")

with tab3:
    st.markdown("### User Engagement Analysis")

    # Define engagement levels
    df_temp = df.copy()
    df_temp["engagement_level"] = pd.cut(
        df_temp["sum_gamerounds"],
        bins=[0, 20, 50, 100, float("inf")],
        labels=["Low (0-20)", "Medium (20-50)", "High (50-100)", "Very High (100+)"]
    )

    col1, col2 = st.columns(2)

    with col1:
        # Engagement distribution
        engagement_counts = df_temp["engagement_level"].value_counts()
        fig = px.pie(
            values=engagement_counts.values,
            names=engagement_counts.index,
            title="User Engagement Distribution",
        )
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        # Retention by engagement
        retention_by_engagement = (
            df_temp.groupby("engagement_level", observed=False)["retention_7"].mean().reset_index()
        )
        fig = px.bar(
            retention_by_engagement,
            x="engagement_level",
            y="retention_7",
            title="7-Day Retention by Engagement Level",
            labels={"engagement_level": "Engagement Level", "retention_7": "Retention Rate"},
            color="retention_7",
            color_continuous_scale="Blues",
        )
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)

with tab4:
    st.markdown("### Data Quality Check")

    validator = CookieCatsValidator()
    is_valid, errors = validator.validate(df)

    if is_valid:
        st.success("✅ Data validation passed - no issues found!")
    else:
        st.error("❌ Data validation failed:")
        for error in errors:
            st.warning(f"⚠️ {error}")

    # Data quality metrics
    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Missing Values", df.isnull().sum().sum())

    with col2:
        st.metric("Duplicate User IDs", df["userid"].duplicated().sum())

    with col3:
        st.metric("Data Types Valid", "Yes" if is_valid else "No")

    # Show column info
    with st.expander("📊 Column Information"):
        col_info = pd.DataFrame(
            {
                "Column": df.columns,
                "Type": df.dtypes.astype(str).values,
                "Non-Null Count": df.count().values,
                "Null Count": df.isnull().sum().values,
            }
        )
        st.dataframe(col_info, use_container_width=True)

st.markdown("---")

# Data preprocessing preview
st.subheader("🔧 Data Preprocessing Preview")

if st.button("Run Preprocessing"):
    with st.spinner("Preprocessing data..."):
        preprocessor = CookieCatsPreprocessor(test_size=0.2, random_state=42)
        df_processed, train_df, test_df = preprocessor.preprocess(df)

        st.success("✅ Preprocessing completed!")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Processed Rows", f"{len(df_processed):,}")

        with col2:
            st.metric("Training Set", f"{len(train_df):,}")

        with col3:
            st.metric("Test Set", f"{len(test_df):,}")

        with st.expander("📋 View Processed Data Sample"):
            st.dataframe(df_processed.head(50), use_container_width=True)

        # Show new features
        st.markdown("**New Features Created:**")
        new_cols = set(df_processed.columns) - set(df.columns)
        if new_cols:
            st.write(", ".join(new_cols))
        else:
            st.info("No new features created")

st.markdown("---")
st.info("💡 **Next Step:** Go to 'Bayesian Analysis' page to run the A/B test!")
