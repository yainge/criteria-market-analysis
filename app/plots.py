"""Visualization functions for multi-criteria comparison."""

from typing import List, Optional
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import numpy as np


def create_radar_chart(
    df: pd.DataFrame,
    countries: List[str],
    title: str = "Multi-Criteria Comparison",
    use_categories: bool = False
) -> go.Figure:
    """
    Create a radar (spider) chart comparing countries across criteria.

    Args:
        df: DataFrame with columns: country, category, subcriterion, plot_value
            (or category_score if use_categories=True)
        countries: List of country names to plot
        title: Chart title
        use_categories: If True, use category-level aggregated scores instead of
                       individual sub-criteria

    Returns:
        Plotly Figure object
    """
    fig = go.Figure()

    if use_categories and 'category_score' in df.columns:
        # Use aggregated category scores
        for country in countries:
            country_data = df[df['country'] == country]
            categories = country_data['category'].tolist()
            values = country_data['category_score'].tolist()

            # Close the radar chart
            categories_closed = categories + [categories[0]]
            values_closed = values + [values[0]]

            fig.add_trace(go.Scatterpolar(
                r=values_closed,
                theta=categories_closed,
                name=country,
                fill='toself',
                opacity=0.6
            ))
    else:
        # Use individual sub-criteria
        for country in countries:
            country_data = df[df['country'] == country]
            criteria_labels = country_data['subcriterion'].tolist()
            values = country_data['plot_value'].tolist()

            # Close the radar chart
            criteria_closed = criteria_labels + [criteria_labels[0]]
            values_closed = values + [values[0]]

            fig.add_trace(go.Scatterpolar(
                r=values_closed,
                theta=criteria_closed,
                name=country,
                fill='toself',
                opacity=0.6
            ))

    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 1]
            )
        ),
        showlegend=True,
        title=title,
        height=600
    )

    return fig


def create_bar_chart(
    df: pd.DataFrame,
    countries: List[str],
    criterion_filter: Optional[str] = None,
    title: str = "Criterion Comparison"
) -> go.Figure:
    """
    Create a grouped bar chart comparing countries for specific criteria.

    Args:
        df: DataFrame with columns: country, subcriterion, plot_value, unit
        countries: List of country names to plot
        criterion_filter: Optional sub-criterion to filter by (show only one)
        title: Chart title

    Returns:
        Plotly Figure object
    """
    df_filtered = df[df['country'].isin(countries)].copy()

    if criterion_filter:
        df_filtered = df_filtered[df_filtered['subcriterion'] == criterion_filter]

    # Create grouped bar chart
    fig = px.bar(
        df_filtered,
        x='subcriterion',
        y='plot_value',
        color='country',
        barmode='group',
        title=title,
        labels={'plot_value': 'Value', 'subcriterion': 'Criterion'},
        hover_data=['unit']
    )

    fig.update_layout(
        xaxis_tickangle=-45,
        height=500,
        showlegend=True
    )

    return fig


def create_heatmap(
    df: pd.DataFrame,
    countries: List[str],
    category_filter: Optional[str] = None,
    title: str = "Normalized Scores Heatmap"
) -> go.Figure:
    """
    Create a heatmap showing normalized scores for countries vs criteria.

    Args:
        df: DataFrame with columns: country, category, subcriterion, plot_value
        countries: List of country names to include
        category_filter: Optional category name to filter by
        title: Chart title

    Returns:
        Plotly Figure object
    """
    df_filtered = df[df['country'].isin(countries)].copy()

    if category_filter:
        df_filtered = df_filtered[df_filtered['category'] == category_filter]

    # Pivot to create matrix: countries as rows, criteria as columns
    pivot_df = df_filtered.pivot_table(
        index='country',
        columns='subcriterion',
        values='plot_value',
        aggfunc='mean'
    )

    # Create heatmap
    fig = go.Figure(data=go.Heatmap(
        z=pivot_df.values,
        x=pivot_df.columns,
        y=pivot_df.index,
        colorscale='RdYlGn',
        zmid=0.5,
        zmin=0,
        zmax=1,
        text=np.round(pivot_df.values, 2),
        texttemplate='%{text}',
        textfont={"size": 10},
        colorbar=dict(title="Score")
    ))

    fig.update_layout(
        title=title,
        xaxis_title="Criterion",
        yaxis_title="Country",
        xaxis_tickangle=-45,
        height=400 + len(countries) * 40,
        width=800
    )

    return fig


def create_overall_scores_bar(
    scores_df: pd.DataFrame,
    title: str = "Overall Country Scores"
) -> go.Figure:
    """
    Create a simple bar chart showing overall weighted scores per country.

    Args:
        scores_df: DataFrame with columns: country, score
        title: Chart title

    Returns:
        Plotly Figure object
    """
    fig = px.bar(
        scores_df.sort_values('score', ascending=False),
        x='country',
        y='score',
        title=title,
        labels={'score': 'Weighted Score', 'country': 'Country'},
        color='score',
        color_continuous_scale='RdYlGn',
        range_color=[0, 1]
    )

    fig.update_layout(
        showlegend=False,
        height=400
    )

    return fig


def create_category_comparison_bar(
    category_scores_df: pd.DataFrame,
    countries: List[str],
    title: str = "Scores by Category"
) -> go.Figure:
    """
    Create grouped bar chart showing category-level scores for each country.

    Args:
        category_scores_df: DataFrame with columns: country, category, category_score
        countries: List of countries to include
        title: Chart title

    Returns:
        Plotly Figure object
    """
    df_filtered = category_scores_df[category_scores_df['country'].isin(countries)]

    fig = px.bar(
        df_filtered,
        x='category',
        y='category_score',
        color='country',
        barmode='group',
        title=title,
        labels={'category_score': 'Category Score', 'category': 'Category'}
    )

    fig.update_layout(
        xaxis_tickangle=-45,
        height=500,
        showlegend=True,
        yaxis_range=[0, 1]
    )

    return fig
