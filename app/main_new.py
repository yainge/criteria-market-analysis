"""Main Streamlit application for market criteria evaluation - Updated for PDF report data model."""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from pathlib import Path
import sys

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.config import (
    CATEGORIES, COUNTRY_SCORES, CountryId,
    compute_total_score, compute_category_score,
    get_countries
)


# Page configuration
st.set_page_config(
    page_title="Criteria Market Analysis Evaluation",
    page_icon="⚡",
    layout="wide"
)


def render_header():
    """Render the application header."""
    st.title("Criteria Market Analysis Evaluation")
    st.markdown("Multi-criteria analysis for BESS market attractiveness")
    st.markdown("---")


def render_country_scores_table(country: CountryId):
    """Render detailed scores table for a specific country."""
    st.subheader(f"{country} - Detailed Scores")

    country_data = COUNTRY_SCORES[country]

    # Build table data
    rows = []
    for category in CATEGORIES:
        # Category header row
        rows.append({
            "Category": f"**{category.name}**",
            "Criterion": "",
            "Value": "",
            "Normalized": "",
            "Weight (%)": f"**{category.weight_percent}**",
            "Score": f"**{compute_category_score(country, category.id):.2f}**"
        })

        # Sub-criteria rows
        for criterion in category.criteria:
            for sc in criterion.sub_criteria:
                score_data = country_data.get(sc.id)
                if score_data:
                    rows.append({
                        "Category": "",
                        "Criterion": sc.name,
                        "Value": str(score_data.value),
                        "Normalized": f"{score_data.normalized:.3f}" if score_data.normalized is not None else "–",
                        "Weight (%)": str(sc.weight_percent),
                        "Score": f"{score_data.score:.2f}" if score_data.score is not None else "–"
                    })

    # Total row
    total_score = compute_total_score(country)
    rows.append({
        "Category": "**TOTAL**",
        "Criterion": "",
        "Value": "",
        "Normalized": "",
        "Weight (%)": "**100**",
        "Score": f"**{total_score:.2f}**"
    })

    df = pd.DataFrame(rows)
    st.dataframe(df, use_container_width=True, hide_index=True)


def render_comparison_chart():
    """Render comparison bar chart for all countries."""
    st.subheader("Overall Country Scores")

    countries = list(get_countries())
    scores = [compute_total_score(c) for c in countries]

    # Create bar chart
    fig = go.Figure(data=[
        go.Bar(
            x=countries,
            y=scores,
            text=[f"{s:.2f}" for s in scores],
            textposition='auto',
            marker_color=['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728']
        )
    ])

    fig.update_layout(
        title="Total Scores by Country",
        xaxis_title="Country",
        yaxis_title="Total Score",
        height=400,
        showlegend=False
    )

    st.plotly_chart(fig, use_container_width=True)


def render_category_comparison():
    """Render category-level comparison across countries."""
    st.subheader("Scores by Category")

    countries = list(get_countries())
    data_for_chart = []

    for category in CATEGORIES:
        for country in countries:
            score = compute_category_score(country, category.id)
            data_for_chart.append({
                "Country": country,
                "Category": category.name,
                "Score": score
            })

    df = pd.DataFrame(data_for_chart)

    fig = px.bar(
        df,
        x="Category",
        y="Score",
        color="Country",
        barmode="group",
        text="Score",
        height=500
    )

    fig.update_traces(texttemplate='%{text:.1f}', textposition='outside')
    fig.update_layout(
        xaxis_title="",
        yaxis_title="Score",
        legend_title="Country",
        xaxis={'categoryorder': 'total descending'}
    )

    st.plotly_chart(fig, use_container_width=True)


def render_heatmap():
    """Render heatmap of category scores."""
    st.subheader("Category Score Heatmap")

    countries = list(get_countries())
    categories = [cat.name for cat in CATEGORIES]

    # Build matrix
    matrix = []
    for category in CATEGORIES:
        row = []
        for country in countries:
            score = compute_category_score(country, category.id)
            row.append(score)
        matrix.append(row)

    fig = go.Figure(data=go.Heatmap(
        z=matrix,
        x=countries,
        y=categories,
        colorscale='RdYlGn',
        text=[[f"{val:.1f}" for val in row] for row in matrix],
        texttemplate="%{text}",
        textfont={"size": 12},
        colorbar=dict(title="Score")
    ))

    fig.update_layout(
        title="Category Scores by Country",
        xaxis_title="Country",
        yaxis_title="Category",
        height=500
    )

    st.plotly_chart(fig, use_container_width=True)


def render_criteria_weights():
    """Render criteria structure and weights."""
    st.subheader("Criteria Structure and Weights")

    for category in CATEGORIES:
        with st.expander(f"{category.name} (Category Weight: {category.weight_percent}%)"):
            rows = []
            for criterion in category.criteria:
                for sc in criterion.sub_criteria:
                    rows.append({
                        "Sub-Criterion": sc.name,
                        "Weight (%)": sc.weight_percent,
                        "Direction": sc.direction.replace("_", " ").title(),
                        "Unit": sc.default_unit
                    })

            df = pd.DataFrame(rows)
            st.dataframe(df, use_container_width=True, hide_index=True)


def main():
    """Main application entry point."""
    render_header()

    # Sidebar navigation
    st.sidebar.title("Navigation")
    page = st.sidebar.radio(
        "Select View:",
        ["Overview", "Country Details", "Criteria Structure"]
    )

    if page == "Overview":
        st.header("Overview")

        col1, col2 = st.columns(2)

        with col1:
            render_comparison_chart()

        with col2:
            # Summary table
            st.subheader("Score Summary")
            countries = list(get_countries())
            summary_data = []
            for country in countries:
                summary_data.append({
                    "Country": country,
                    "Total Score": f"{compute_total_score(country):.2f}"
                })

            df_summary = pd.DataFrame(summary_data)
            st.dataframe(df_summary, use_container_width=True, hide_index=True)

        st.markdown("---")
        render_category_comparison()

        st.markdown("---")
        render_heatmap()

    elif page == "Country Details":
        st.header("Country Details")

        country = st.selectbox(
            "Select Country:",
            options=list(get_countries())
        )

        if country:
            render_country_scores_table(country)

            st.markdown("---")
            st.subheader(f"{country} - Category Breakdown")

            # Category breakdown chart
            categories = [cat.name for cat in CATEGORIES]
            scores = [compute_category_score(country, cat.id) for cat in CATEGORIES]

            fig = go.Figure(data=[
                go.Bar(
                    x=categories,
                    y=scores,
                    text=[f"{s:.2f}" for s in scores],
                    textposition='auto'
                )
            ])

            fig.update_layout(
                title=f"{country} - Scores by Category",
                xaxis_title="",
                yaxis_title="Score",
                height=400,
                showlegend=False
            )

            st.plotly_chart(fig, use_container_width=True)

    elif page == "Criteria Structure":
        st.header("Criteria Structure")
        render_criteria_weights()

        st.markdown("---")
        st.subheader("Category Weights")

        cat_data = []
        for category in CATEGORIES:
            cat_data.append({
                "Category": category.name,
                "Weight (%)": category.weight_percent,
                "Number of Sub-Criteria": sum(len(c.sub_criteria) for c in category.criteria)
            })

        df_cats = pd.DataFrame(cat_data)
        st.dataframe(df_cats, use_container_width=True, hide_index=True)


if __name__ == "__main__":
    main()
