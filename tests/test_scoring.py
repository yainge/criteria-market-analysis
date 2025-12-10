"""Tests for scoring and normalization logic."""

import pytest
import pandas as pd
import numpy as np

from app.scoring import ScoreCalculator


@pytest.fixture
def sample_data():
    """Create sample data for testing."""
    return pd.DataFrame({
        'country': ['A', 'B', 'C', 'A', 'B', 'C'],
        'category': ['Cat1', 'Cat1', 'Cat1', 'Cat2', 'Cat2', 'Cat2'],
        'criterion': ['Crit1', 'Crit1', 'Crit1', 'Crit2', 'Crit2', 'Crit2'],
        'subcriterion': ['sub1', 'sub1', 'sub1', 'sub2', 'sub2', 'sub2'],
        'value': [10, 20, 30, 5, 10, 15],
        'unit': ['score', 'score', 'score', 'score', 'score', 'score'],
        'direction': ['higher_is_better', 'higher_is_better', 'higher_is_better',
                     'lower_is_better', 'lower_is_better', 'lower_is_better']
    })


def test_normalize_min_max_higher_is_better(sample_data):
    """Test normalization for higher_is_better criteria."""
    calculator = ScoreCalculator()

    df_filtered = sample_data[sample_data['subcriterion'] == 'sub1'].copy()
    result = calculator.normalize_min_max(df_filtered, respect_direction=True)

    # For values [10, 20, 30], normalized should be [0, 0.5, 1]
    normalized_values = result.sort_values('value')['normalized_value'].values
    assert np.allclose(normalized_values, [0.0, 0.5, 1.0])


def test_normalize_min_max_lower_is_better(sample_data):
    """Test normalization for lower_is_better criteria with inversion."""
    calculator = ScoreCalculator()

    df_filtered = sample_data[sample_data['subcriterion'] == 'sub2'].copy()
    result = calculator.normalize_min_max(df_filtered, respect_direction=True)

    # For values [5, 10, 15] with lower_is_better, normalized should be [1, 0.5, 0]
    result_sorted = result.sort_values('value')
    normalized_values = result_sorted['normalized_value'].values
    assert np.allclose(normalized_values, [1.0, 0.5, 0.0])


def test_normalize_min_max_no_direction_respect(sample_data):
    """Test normalization without respecting direction."""
    calculator = ScoreCalculator()

    df_filtered = sample_data[sample_data['subcriterion'] == 'sub2'].copy()
    result = calculator.normalize_min_max(df_filtered, respect_direction=False)

    # Without respecting direction, should just do standard min-max
    normalized_values = result.sort_values('value')['normalized_value'].values
    assert np.allclose(normalized_values, [0.0, 0.5, 1.0])


def test_normalize_identical_values():
    """Test normalization when all values are identical."""
    calculator = ScoreCalculator()

    df = pd.DataFrame({
        'country': ['A', 'B', 'C'],
        'category': ['Cat', 'Cat', 'Cat'],
        'criterion': ['Crit', 'Crit', 'Crit'],
        'subcriterion': ['sub', 'sub', 'sub'],
        'value': [5.0, 5.0, 5.0],
        'direction': ['higher_is_better', 'higher_is_better', 'higher_is_better']
    })

    result = calculator.normalize_min_max(df)

    # All values should be normalized to 0.5
    assert np.allclose(result['normalized_value'].values, [0.5, 0.5, 0.5])


def test_calculate_weighted_scores(sample_data):
    """Test weighted score calculation."""
    calculator = ScoreCalculator()

    df_normalized = calculator.normalize_min_max(sample_data, respect_direction=True)

    weights = {'sub1': 50.0, 'sub2': 50.0}  # Percentages
    scores = calculator.calculate_weighted_scores(df_normalized, weights)

    assert len(scores) == 3
    assert 'country' in scores.columns
    assert 'score' in scores.columns

    # All scores should be between 0 and 1
    assert (scores['score'] >= 0).all()
    assert (scores['score'] <= 1).all()


def test_calculate_weighted_scores_with_disabled_criteria(sample_data):
    """Test weighted scoring with some criteria disabled."""
    calculator = ScoreCalculator()

    df_normalized = calculator.normalize_min_max(sample_data, respect_direction=True)

    weights = {'sub1': 100.0, 'sub2': 100.0}  # Percentages
    enabled = {'sub1': True, 'sub2': False}

    scores = calculator.calculate_weighted_scores(df_normalized, weights, enabled)

    # Should only consider sub1
    assert len(scores) == 3

    # Country C should have highest score (has highest sub1 value)
    highest_country = scores.loc[scores['score'].idxmax(), 'country']
    assert highest_country == 'C'


def test_get_category_scores(sample_data):
    """Test category-level score calculation."""
    calculator = ScoreCalculator()

    df_normalized = calculator.normalize_min_max(sample_data, respect_direction=True)

    weights = {'sub1': 100.0, 'sub2': 100.0}  # Percentages
    category_scores = calculator.get_category_scores(df_normalized, weights)

    assert 'country' in category_scores.columns
    assert 'category' in category_scores.columns
    assert 'category_score' in category_scores.columns

    # Should have 6 rows (3 countries × 2 categories)
    assert len(category_scores) == 6


def test_prepare_comparison_data(sample_data):
    """Test preparing data for visualization."""
    calculator = ScoreCalculator()

    df_normalized = calculator.normalize_min_max(sample_data, respect_direction=True)

    # Test with normalized values
    result_norm = calculator.prepare_comparison_data(
        df_normalized,
        ['A', 'B'],
        use_normalized=True
    )

    assert 'plot_value' in result_norm.columns
    assert len(result_norm) == 4  # 2 countries × 2 criteria

    # Test with raw values
    result_raw = calculator.prepare_comparison_data(
        df_normalized,
        ['A', 'B'],
        use_normalized=False
    )

    assert 'plot_value' in result_raw.columns
    # Raw values should match original values
    assert result_raw[result_raw['country'] == 'A']['plot_value'].tolist()[0] == 10


def test_normalization_with_nan_values():
    """Test normalization handles NaN values correctly."""
    calculator = ScoreCalculator()

    df = pd.DataFrame({
        'country': ['A', 'B', 'C'],
        'category': ['Cat', 'Cat', 'Cat'],
        'criterion': ['Crit', 'Crit', 'Crit'],
        'subcriterion': ['sub', 'sub', 'sub'],
        'value': [10, np.nan, 30],
        'direction': ['higher_is_better', 'higher_is_better', 'higher_is_better']
    })

    result = calculator.normalize_min_max(df)

    # Should normalize non-NaN values correctly
    assert result.loc[result['country'] == 'A', 'normalized_value'].values[0] == 0.0
    assert result.loc[result['country'] == 'C', 'normalized_value'].values[0] == 1.0
    # NaN should remain NaN
    assert pd.isna(result.loc[result['country'] == 'B', 'normalized_value'].values[0])


def test_hierarchical_weighting_with_category_weights(sample_data):
    """Test hierarchical weighting with both criterion and category weights."""
    calculator = ScoreCalculator()

    df_normalized = calculator.normalize_min_max(sample_data, respect_direction=True)

    # Set different weights at criterion and category levels (as percentages)
    weights = {'sub1': 100.0, 'sub2': 100.0}  # Each sub-criterion is 100% of its category
    category_weights = {'Cat1': 66.67, 'Cat2': 33.33}  # Cat1 has double weight of Cat2

    scores = calculator.calculate_weighted_scores(
        df_normalized,
        weights,
        category_weights=category_weights
    )

    # Should have 3 country scores
    assert len(scores) == 3
    assert all(scores['score'] >= 0) and all(scores['score'] <= 1)

    # Calculate manually for country C
    # Cat1/sub1: normalized=1.0, weight=100%, cat_weight=66.67% -> 1.0 * 1.0 * 0.6667 = 0.6667
    # Cat2/sub2: normalized=0.0, weight=100%, cat_weight=33.33% -> 0.0 * 1.0 * 0.3333 = 0.0
    # Total weighted: 0.6667, Total weight: 0.6667 + 0.3333 = 1.0
    # Score: 0.6667 / 1.0 = 0.6667
    country_c_score = scores.loc[scores['country'] == 'C', 'score'].values[0]
    assert np.isclose(country_c_score, 0.6667, atol=0.01)


def test_category_weights_disable_entire_category(sample_data):
    """Test that setting category weight to 0 disables all criteria in that category."""
    calculator = ScoreCalculator()

    df_normalized = calculator.normalize_min_max(sample_data, respect_direction=True)

    weights = {'sub1': 100.0, 'sub2': 100.0}  # Percentages
    category_weights = {'Cat1': 0.0, 'Cat2': 100.0}  # Disable Cat1

    scores = calculator.calculate_weighted_scores(
        df_normalized,
        weights,
        category_weights=category_weights
    )

    # Should only consider Cat2 criteria
    # Country A has lowest value in Cat2 (lower_is_better), so should have highest score
    highest_country = scores.loc[scores['score'].idxmax(), 'country']
    assert highest_country == 'A'


def test_mixed_weights_and_enabled_flags(sample_data):
    """Test combination of criterion weights, category weights, and enabled flags."""
    calculator = ScoreCalculator()

    df_normalized = calculator.normalize_min_max(sample_data, respect_direction=True)

    weights = {'sub1': 100.0, 'sub2': 100.0}  # Percentages
    enabled = {'sub1': False, 'sub2': True}  # Disable sub1
    category_weights = {'Cat1': 33.33, 'Cat2': 66.67}  # Cat2 has double weight

    scores = calculator.calculate_weighted_scores(
        df_normalized,
        weights,
        enabled,
        category_weights
    )

    # Should only consider Cat2/sub2 with higher category weight
    assert len(scores) == 3

    # Country A should have highest score (lowest value in lower_is_better criterion)
    highest_country = scores.loc[scores['score'].idxmax(), 'country']
    assert highest_country == 'A'
