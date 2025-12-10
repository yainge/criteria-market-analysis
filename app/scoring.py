"""Scoring and normalization logic for multi-criteria evaluation."""

from typing import Dict, List, Optional
import pandas as pd
import numpy as np


class ScoreCalculator:
    """
    Handles normalization and weighted scoring of country criteria.

    The calculator supports pluggable normalization methods and
    weighted aggregation with criterion enable/disable functionality.
    """

    def __init__(self):
        """Initialize the score calculator."""
        pass

    def normalize_min_max(self, df: pd.DataFrame, respect_direction: bool = True) -> pd.DataFrame:
        """
        Apply min-max normalization to values, mapping to [0, 1].

        Normalization is performed per sub-criterion across all countries.
        If respect_direction is True, "lower_is_better" criteria are inverted.

        Args:
            df: DataFrame with columns: country, category, criterion, subcriterion,
                value, direction
            respect_direction: Whether to invert scale for "lower_is_better" criteria

        Returns:
            DataFrame with additional 'normalized_value' column
        """
        df = df.copy()
        df['normalized_value'] = np.nan

        # Group by sub-criterion and normalize
        for (category, criterion, subcriterion), group in df.groupby(
            ['category', 'criterion', 'subcriterion']
        ):
            values = group['value'].values
            direction = group['direction'].iloc[0]

            # Skip if all values are NaN or all identical
            if pd.isna(values).all():
                continue

            valid_mask = ~pd.isna(values)
            if valid_mask.sum() < 2:
                # Only one valid value, set to 0.5
                df.loc[group.index[valid_mask], 'normalized_value'] = 0.5
                continue

            min_val = np.nanmin(values)
            max_val = np.nanmax(values)

            if min_val == max_val:
                # All values are identical
                df.loc[group.index, 'normalized_value'] = 0.5
                continue

            # Normalize to [0, 1]
            normalized = (values - min_val) / (max_val - min_val)

            # Invert if lower is better
            if respect_direction and direction == "lower_is_better":
                normalized = 1.0 - normalized

            df.loc[group.index, 'normalized_value'] = normalized

        return df

    def calculate_weighted_scores(
        self,
        df: pd.DataFrame,
        weights: Dict[str, float],
        enabled_criteria: Optional[Dict[str, bool]] = None,
        category_weights: Optional[Dict[str, float]] = None
    ) -> pd.DataFrame:
        """
        Calculate weighted aggregate scores for each country with hierarchical weighting.

        Supports two-level weighting:
        1. Criterion-level weights (within each category) - percentages that sum to 100% per category
        2. Category-level weights - percentages that sum to 100% across all categories

        Args:
            df: DataFrame with 'normalized_value' column (from normalize_min_max)
            weights: Dictionary mapping subcriterion to weight (percentage, 0-100)
            enabled_criteria: Dictionary mapping subcriterion to boolean (enabled/disabled)
            category_weights: Dictionary mapping category name to weight (percentage, 0-100)

        Returns:
            DataFrame with columns: country, score
        """
        df = df.copy()

        # Apply enabled/disabled logic and criterion weights (convert percentages to decimals)
        if enabled_criteria is not None:
            df['criterion_weight'] = df['subcriterion'].map(
                lambda sc: (weights.get(sc, 0.0) / 100.0) if enabled_criteria.get(sc, True) else 0.0
            )
        else:
            df['criterion_weight'] = df['subcriterion'].map(lambda sc: weights.get(sc, 0.0) / 100.0)

        # Apply category weights (convert percentages to decimals)
        if category_weights is not None:
            df['category_weight'] = df['category'].map(lambda c: category_weights.get(c, 0.0) / 100.0)
        else:
            df['category_weight'] = 1.0

        # Calculate combined weight (criterion weight × category weight)
        df['weight'] = df['criterion_weight'] * df['category_weight']

        # Calculate weighted contribution for each row
        df['weighted_score'] = df['normalized_value'] * df['weight']

        # Group by country and sum
        country_scores = df.groupby('country').agg({
            'weighted_score': 'sum',
            'weight': 'sum'
        }).reset_index()

        # Normalize by total weight to get final score
        country_scores['score'] = np.where(
            country_scores['weight'] > 0,
            country_scores['weighted_score'] / country_scores['weight'],
            0.0
        )

        return country_scores[['country', 'score']]

    def get_category_scores(
        self,
        df: pd.DataFrame,
        weights: Dict[str, float],
        enabled_criteria: Optional[Dict[str, bool]] = None,
        category_weights: Optional[Dict[str, float]] = None
    ) -> pd.DataFrame:
        """
        Calculate weighted scores aggregated by category for each country.

        Note: This returns the average score within each category (before
        applying category weights), useful for understanding category-level
        performance. For overall scores with category weights, use
        calculate_weighted_scores().

        Args:
            df: DataFrame with 'normalized_value' column
            weights: Dictionary mapping subcriterion to weight (percentage, 0-100)
            enabled_criteria: Dictionary mapping subcriterion to boolean
            category_weights: Optional, for display purposes only

        Returns:
            DataFrame with columns: country, category, category_score
        """
        df = df.copy()

        # Apply enabled/disabled logic and weights (convert percentages to decimals)
        if enabled_criteria is not None:
            df['weight'] = df['subcriterion'].map(
                lambda sc: (weights.get(sc, 0.0) / 100.0) if enabled_criteria.get(sc, True) else 0.0
            )
        else:
            df['weight'] = df['subcriterion'].map(lambda sc: weights.get(sc, 0.0) / 100.0)

        df['weighted_score'] = df['normalized_value'] * df['weight']

        # Group by country and category
        category_scores = df.groupby(['country', 'category']).agg({
            'weighted_score': 'sum',
            'weight': 'sum'
        }).reset_index()

        # Normalize by category weight to get average within category
        category_scores['category_score'] = np.where(
            category_scores['weight'] > 0,
            category_scores['weighted_score'] / category_scores['weight'],
            0.0
        )

        return category_scores[['country', 'category', 'category_score']]

    def prepare_comparison_data(
        self,
        df: pd.DataFrame,
        countries: List[str],
        use_normalized: bool = True
    ) -> pd.DataFrame:
        """
        Prepare data for visualization by filtering and selecting appropriate values.

        Args:
            df: DataFrame with both 'value' and 'normalized_value' columns
            countries: List of countries to include
            use_normalized: Whether to use normalized values or raw values

        Returns:
            DataFrame ready for plotting
        """
        df_filtered = df[df['country'].isin(countries)].copy()

        if use_normalized and 'normalized_value' in df_filtered.columns:
            df_filtered['plot_value'] = df_filtered['normalized_value']
        else:
            df_filtered['plot_value'] = df_filtered['value']

        return df_filtered
