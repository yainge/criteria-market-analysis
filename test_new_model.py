#!/usr/bin/env python3
"""Test the new data model and verify all scores."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from app.config import (
    CATEGORIES, COUNTRY_SCORES, CountryId,
    compute_total_score, compute_category_score,
    get_countries, get_sub_criterion_by_id
)

def test_data_structure():
    """Test that all data structures are properly defined."""
    print("=" * 80)
    print("DATA STRUCTURE VALIDATION")
    print("=" * 80)
    print()

    # Test categories
    print(f"Number of categories: {len(CATEGORIES)}")
    total_category_weight = sum(cat.weight_percent for cat in CATEGORIES)
    print(f"Total category weights: {total_category_weight}%")
    assert total_category_weight == 100, "Category weights should sum to 100%"
    print("✓ Category weights sum to 100%")
    print()

    # Test criteria within each category
    for category in CATEGORIES:
        print(f"\n{category.name} ({category.weight_percent}%):")
        print(f"  Number of criteria: {len(category.criteria)}")

        # Check if sub-criterion weights sum to 100% within category
        total_sub_weight = sum(
            sc.weight_percent
            for criterion in category.criteria
            for sc in criterion.sub_criteria
        )
        print(f"  Total sub-criterion weights: {total_sub_weight}%")

        # List all sub-criteria
        for criterion in category.criteria:
            for sc in criterion.sub_criteria:
                print(f"    - {sc.name}: {sc.weight_percent}%")

    print("\n" + "=" * 80)
    print("COUNTRY DATA VALIDATION")
    print("=" * 80)
    print()

    # Test country scores
    print(f"Number of countries: {len(COUNTRY_SCORES)}")
    print(f"Countries: {', '.join(COUNTRY_SCORES.keys())}")
    print()

    # Verify each country has scores for all sub-criteria
    all_sub_criteria_ids = set()
    for category in CATEGORIES:
        for criterion in category.criteria:
            for sc in criterion.sub_criteria:
                all_sub_criteria_ids.add(sc.id)

    print(f"Total number of sub-criteria: {len(all_sub_criteria_ids)}")
    print()

    for country in COUNTRY_SCORES.keys():
        country_sc_ids = set(COUNTRY_SCORES[country].keys())
        print(f"{country}:")
        print(f"  Has scores for {len(country_sc_ids)} sub-criteria")

        # Check for missing or extra sub-criteria
        missing = all_sub_criteria_ids - country_sc_ids
        extra = country_sc_ids - all_sub_criteria_ids

        if missing:
            print(f"  ⚠️  Missing scores for: {missing}")
        if extra:
            print(f"  ⚠️  Extra scores for: {extra}")
        if not missing and not extra:
            print(f"  ✓ All sub-criteria covered")

    print("\n" + "=" * 80)
    print("SCORE CALCULATIONS")
    print("=" * 80)
    print()

    # Calculate and display all scores
    for country in COUNTRY_SCORES.keys():
        print(f"\n{country}:")
        print("-" * 60)

        for category in CATEGORIES:
            cat_score = compute_category_score(country, category.id)
            print(f"  {category.name:50s}: {cat_score:7.2f}")

        total = compute_total_score(country)
        print(f"  {'TOTAL':50s}: {total:7.2f}")

    print("\n" + "=" * 80)
    print("EXPECTED TOTALS FROM APPENDIX")
    print("=" * 80)
    print()

    # Note: These are the expected totals from the Appendix tables
    # We verify our calculations match
    expected_totals = {
        "Greece": 377.38,
        "Finland": 323.71,
        "Bulgaria": 318.41,
        "Portugal": 248.56
    }

    print("Comparison with expected totals:")
    print()
    all_match = True
    for country, expected in expected_totals.items():
        calculated = compute_total_score(country)
        match = abs(calculated - expected) < 0.1
        status = "✓" if match else "✗"
        print(f"  {status} {country:12s}: Expected {expected:7.2f}, Got {calculated:7.2f}")
        if not match:
            all_match = False

    print()
    if all_match:
        print("✓ All totals match expected values from Appendix!")
    else:
        print("⚠️  Some totals don't match. Please review.")

    print("\n" + "=" * 80)


if __name__ == "__main__":
    test_data_structure()
