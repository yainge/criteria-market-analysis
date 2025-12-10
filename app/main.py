"""Main Streamlit application for market criteria evaluation."""

import streamlit as st
import pandas as pd
from pathlib import Path
import sys

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.data_model import DataModel
from app.scoring import ScoreCalculator
from app.plots import (
    create_radar_chart,
    create_bar_chart,
    create_heatmap,
    create_overall_scores_bar,
    create_category_comparison_bar
)
from app.config import get_all_sub_criteria, get_category_names, CATEGORIES


# Page configuration
st.set_page_config(
    page_title="Criteria Market Analysis Evaluation",
    page_icon="⚡",
    layout="wide"
)


@st.cache_resource
def load_data_model():
    """Load the data model (cached for performance)."""
    data_file = Path(__file__).parent.parent / "data" / "country_values.csv"
    return DataModel(str(data_file))


def initialize_session_state():
    """Initialize session state variables."""
    if 'weights' not in st.session_state:
        # Initialize sub-criteria weights to equal percentages within each category
        st.session_state.weights = {}
        for category in CATEGORIES:
            num_criteria = sum(len(criterion.sub_criteria) for criterion in category.criteria)
            equal_weight = 100.0 / num_criteria if num_criteria > 0 else 0.0
            for criterion in category.criteria:
                for sc in criterion.sub_criteria:
                    st.session_state.weights[sc.short_label] = equal_weight

    if 'enabled_criteria' not in st.session_state:
        # Initialize all criteria as enabled
        st.session_state.enabled_criteria = {
            sc.short_label: True
            for _, _, sc in get_all_sub_criteria()
        }

    if 'category_weights' not in st.session_state:
        # Initialize all category weights to equal percentages (20% each for 5 categories)
        num_categories = len(CATEGORIES)
        equal_weight = 100.0 / num_categories if num_categories > 0 else 0.0
        st.session_state.category_weights = {
            category.name: equal_weight
            for category in CATEGORIES
        }

    if 'selected_countries' not in st.session_state:
        st.session_state.selected_countries = []

    if 'use_normalized' not in st.session_state:
        st.session_state.use_normalized = True


def render_data_management_tab(data_model: DataModel):
    """Render the data management tab."""
    st.header("Data Management")

    countries = data_model.get_countries()

    col1, col2 = st.columns([3, 1])

    with col1:
        selected_country = st.selectbox(
            "Select country to view/edit",
            options=countries,
            key="edit_country_select"
        )

    with col2:
        st.write("")
        st.write("")
        if st.button("Save All Changes"):
            data_model.save_data()
            st.success("Data saved successfully!")

    if selected_country:
        st.subheader(f"Data for {selected_country}")

        country_data = data_model.get_country_data(selected_country)

        # Group by category for better organization
        for category_name in get_category_names():
            with st.expander(f"**{category_name}**", expanded=True):
                category_data = country_data[country_data['category'] == category_name]

                for idx, row in category_data.iterrows():
                    col1, col2, col3, col4 = st.columns([3, 1, 1, 2])

                    with col1:
                        st.write(f"**{row['criterion']}**")

                    with col2:
                        new_value = st.number_input(
                            "Value",
                            value=float(row['value']) if pd.notna(row['value']) else 0.0,
                            key=f"value_{idx}",
                            label_visibility="collapsed"
                        )
                        if new_value != row['value']:
                            data_model.update_value(
                                selected_country,
                                row['category'],
                                row['criterion'],
                                row['subcriterion'],
                                value=new_value
                            )

                    with col3:
                        st.text_input(
                            "Unit",
                            value=row['unit'],
                            key=f"unit_{idx}",
                            disabled=True,
                            label_visibility="collapsed"
                        )

                    with col4:
                        new_source = st.text_input(
                            "Source",
                            value=row['source'] if pd.notna(row['source']) else "",
                            key=f"source_{idx}",
                            label_visibility="collapsed"
                        )
                        if new_source != row['source']:
                            data_model.update_value(
                                selected_country,
                                row['category'],
                                row['criterion'],
                                row['subcriterion'],
                                source=new_source
                            )

    # Add new country section
    st.divider()
    st.subheader("Add New Country")

    col1, col2 = st.columns([3, 1])

    with col1:
        new_country_name = st.text_input("Country name", key="new_country_input")

    with col2:
        st.write("")
        st.write("")
        if st.button("Add Country"):
            if new_country_name:
                try:
                    data_model.add_country(new_country_name)
                    data_model.save_data()
                    st.success(f"Added {new_country_name}")
                    st.rerun()
                except ValueError as e:
                    st.error(str(e))


def render_weighting_tab(data_model: DataModel):
    """Render the weighting and options tab."""
    st.header("Comparison Settings")

    countries = data_model.get_countries()

    # Country selection
    st.subheader("Select Countries to Compare")
    selected = st.multiselect(
        "Choose up to 5 countries",
        options=countries,
        default=st.session_state.selected_countries[:5] if st.session_state.selected_countries else countries[:3],
        max_selections=5,
        key="country_multiselect"
    )
    st.session_state.selected_countries = selected

    # Value type toggle
    st.subheader("Value Display")
    use_normalized = st.checkbox(
        "Use normalized values (0-1 scale)",
        value=st.session_state.use_normalized,
        key="normalized_toggle"
    )
    st.session_state.use_normalized = use_normalized

    # Category Weights
    st.subheader("Category Weights (Must Total 100%)")

    st.write("Set the percentage weight for each category. All category weights must sum to 100%.")

    cols = st.columns(2)
    for idx, category in enumerate(CATEGORIES):
        with cols[idx % 2]:
            cat_weight = st.number_input(
                category.name,
                min_value=0.0,
                max_value=100.0,
                value=st.session_state.category_weights.get(category.name, 20.0),
                step=1.0,
                format="%.1f",
                key=f"cat_weight_{category.name}"
            )
            st.session_state.category_weights[category.name] = cat_weight

    total_category_weight = sum(st.session_state.category_weights.values())
    if abs(total_category_weight - 100.0) < 0.01:
        st.success(f"✓ Total category weight: {total_category_weight:.1f}%")
    else:
        st.error(f"⚠ Total category weight: {total_category_weight:.1f}% (must equal 100%)")

    st.divider()

    # Criterion Weights
    st.subheader("Sub-Criteria Weights (Within Categories)")

    st.write("Adjust percentage weights for individual sub-criteria. Within each category, all enabled sub-criteria weights must sum to 100%.")

    # Group by category
    for category in CATEGORIES:
        cat_weight = st.session_state.category_weights.get(category.name, 20.0)
        cat_disabled = cat_weight == 0.0

        # Calculate total weight for this category
        category_sub_criteria = []
        for criterion in category.criteria:
            for sub_criterion in criterion.sub_criteria:
                category_sub_criteria.append(sub_criterion)

        category_total = sum(
            st.session_state.weights.get(sc.short_label, 0.0)
            for sc in category_sub_criteria
            if st.session_state.enabled_criteria.get(sc.short_label, True)
        )

        # Determine if category total is valid
        category_valid = abs(category_total - 100.0) < 0.01 or cat_disabled

        with st.expander(
            f"**{category.name}** (Category: {cat_weight:.1f}%)",
            expanded=False
        ):
            if cat_disabled:
                st.warning("This category is disabled (weight = 0%)")

            for criterion in category.criteria:
                for sub_criterion in criterion.sub_criteria:
                    col1, col2, col3 = st.columns([1, 3, 1])

                    with col1:
                        enabled = st.checkbox(
                            "Enable",
                            value=st.session_state.enabled_criteria.get(sub_criterion.short_label, True),
                            key=f"enable_{sub_criterion.short_label}",
                            label_visibility="collapsed",
                            disabled=cat_disabled
                        )
                        st.session_state.enabled_criteria[sub_criterion.short_label] = enabled and not cat_disabled

                    with col2:
                        weight = st.number_input(
                            sub_criterion.name,
                            min_value=0.0,
                            max_value=100.0,
                            value=st.session_state.weights.get(sub_criterion.short_label, 0.0),
                            step=1.0,
                            format="%.1f",
                            key=f"weight_{sub_criterion.short_label}",
                            disabled=(not enabled) or cat_disabled
                        )
                        st.session_state.weights[sub_criterion.short_label] = weight if (enabled and not cat_disabled) else 0.0

                    with col3:
                        st.caption(f"{weight:.1f}%")

            # Show category total
            if cat_disabled:
                st.info(f"Category total: N/A (disabled)")
            elif category_valid:
                st.success(f"✓ Category total: {category_total:.1f}%")
            else:
                st.error(f"⚠ Category total: {category_total:.1f}% (must equal 100%)")


def render_visualization_tabs(data_model: DataModel, calculator: ScoreCalculator):
    """Render all visualization tabs."""
    selected_countries = st.session_state.selected_countries

    if not selected_countries:
        st.warning("Please select at least one country in the Comparison Settings tab.")
        return

    # Get data for selected countries
    df = data_model.get_values_for_countries(selected_countries)

    # Normalize data
    df_normalized = calculator.normalize_min_max(df, respect_direction=True)

    # Prepare data for plotting
    df_plot = calculator.prepare_comparison_data(
        df_normalized,
        selected_countries,
        use_normalized=st.session_state.use_normalized
    )

    # Calculate scores with category weights
    overall_scores = calculator.calculate_weighted_scores(
        df_normalized,
        st.session_state.weights,
        st.session_state.enabled_criteria,
        st.session_state.category_weights
    )

    category_scores = calculator.get_category_scores(
        df_normalized,
        st.session_state.weights,
        st.session_state.enabled_criteria,
        st.session_state.category_weights
    )

    # Create tabs for different visualizations
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "Overall Scores",
        "Radar Chart",
        "Bar Comparison",
        "Heatmap",
        "Category Breakdown"
    ])

    with tab1:
        st.header("Overall Weighted Scores")
        if len(overall_scores) > 0:
            fig = create_overall_scores_bar(overall_scores)
            st.plotly_chart(fig, use_container_width=True)

            st.subheader("Score Details")
            st.dataframe(
                overall_scores.sort_values('score', ascending=False),
                hide_index=True,
                use_container_width=True
            )
        else:
            st.info("No data available for scoring.")

    with tab2:
        st.header("Multi-Criteria Radar Comparison")

        chart_type = st.radio(
            "Chart level",
            options=["Individual Criteria", "Category Aggregates"],
            horizontal=True
        )

        if chart_type == "Category Aggregates":
            fig = create_radar_chart(
                category_scores,
                selected_countries,
                title="Country Comparison by Category",
                use_categories=True
            )
        else:
            # Filter to enabled criteria only
            df_plot_enabled = df_plot[
                df_plot['subcriterion'].map(
                    lambda sc: st.session_state.enabled_criteria.get(sc, True)
                )
            ].copy()

            fig = create_radar_chart(
                df_plot_enabled,
                selected_countries,
                title="Country Comparison by Criteria"
            )

        st.plotly_chart(fig, use_container_width=True)

    with tab3:
        st.header("Criterion Bar Comparison")

        # Filter to enabled criteria
        df_plot_enabled = df_plot[
            df_plot['subcriterion'].map(
                lambda sc: st.session_state.enabled_criteria.get(sc, True)
            )
        ].copy()

        # Category filter
        selected_category = st.selectbox(
            "Filter by category (optional)",
            options=["All"] + get_category_names(),
            key="bar_category_filter"
        )

        if selected_category != "All":
            df_plot_enabled = df_plot_enabled[df_plot_enabled['category'] == selected_category]

        fig = create_bar_chart(
            df_plot_enabled,
            selected_countries,
            title=f"Comparison - {selected_category if selected_category != 'All' else 'All Categories'}"
        )
        st.plotly_chart(fig, use_container_width=True)

    with tab4:
        st.header("Heatmap View")

        # Category filter
        selected_category_heat = st.selectbox(
            "Filter by category (optional)",
            options=["All"] + get_category_names(),
            key="heatmap_category_filter"
        )

        # Use normalized values for heatmap
        df_heatmap = calculator.prepare_comparison_data(
            df_normalized,
            selected_countries,
            use_normalized=True
        )

        # Filter to enabled criteria
        df_heatmap = df_heatmap[
            df_heatmap['subcriterion'].map(
                lambda sc: st.session_state.enabled_criteria.get(sc, True)
            )
        ].copy()

        category_filter = None if selected_category_heat == "All" else selected_category_heat

        fig = create_heatmap(
            df_heatmap,
            selected_countries,
            category_filter=category_filter,
            title=f"Normalized Scores - {selected_category_heat}"
        )
        st.plotly_chart(fig, use_container_width=True)

    with tab5:
        st.header("Category-Level Breakdown")

        if len(category_scores) > 0:
            fig = create_category_comparison_bar(
                category_scores,
                selected_countries,
                title="Weighted Scores by Category"
            )
            st.plotly_chart(fig, use_container_width=True)

            st.subheader("Category Score Details")
            pivot_table = category_scores.pivot(
                index='country',
                columns='category',
                values='category_score'
            )
            st.dataframe(pivot_table, use_container_width=True)
        else:
            st.info("No category scores available.")


def main():
    """Main application entry point."""
    st.title("Criteria Market Analysis Evaluation")
    st.write("Multi-criteria evaluation tool for comparing country markets in energy trading")

    # Initialize
    initialize_session_state()
    data_model = load_data_model()
    calculator = ScoreCalculator()

    # Create main tabs
    tab1, tab2, tab3 = st.tabs([
        "Data Management",
        "Comparison Settings",
        "Visualizations"
    ])

    with tab1:
        render_data_management_tab(data_model)

    with tab2:
        render_weighting_tab(data_model)

    with tab3:
        render_visualization_tabs(data_model, calculator)


if __name__ == "__main__":
    main()
