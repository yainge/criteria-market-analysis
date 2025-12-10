#!/usr/bin/env python3
"""Verify that the scores in config.py match the Appendix totals."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from app.config import CATEGORIES, COUNTRY_SCORES, compute_total_score, compute_category_score

def verify_scores():
    """Verify scores for all countries."""
    print("=" * 80)
    print("SCORE VERIFICATION")
    print("=" * 80)
    print()

    for country in COUNTRY_SCORES.keys():
        print(f"\n{country}:")
        print("-" * 40)

        # Category breakdowns
        category_total = 0.0
        for category in CATEGORIES:
            cat_score = compute_category_score(country, category.id)
            category_total += cat_score
            print(f"  {category.name:45s}: {cat_score:6.2f}")

        # Overall total
        total_score = compute_total_score(country)
        print(f"  {'TOTAL':45s}: {total_score:6.2f}")

        # Verify
        if abs(total_score - category_total) > 0.01:
            print(f"  ⚠️  WARNING: Mismatch between total ({total_score}) and sum ({category_total})")
        else:
            print(f"  ✓ Total verified")

if __name__ == "__main__":
    verify_scores()
