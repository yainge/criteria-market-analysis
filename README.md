# Criteria Market Analysis

Multi-criteria evaluation tool for comparing country markets in energy trading with Battery Energy Storage Systems (BESS). This application provides systematic analysis of different markets using comprehensive criteria across five key categories to support market expansion decisions.

## Quick Start

### Prerequisites

Install [uv](https://github.com/astral-sh/uv) (fast Python package manager):

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### Run the Application

```bash
./start_app_new.sh
```

The app opens at http://localhost:8501

Or manually:

```bash
uv sync                              # Install dependencies (first time only)
uv run streamlit run app/main_new.py # Run the app
```

### Verify Installation

```bash
uv run python test_new_model.py
```

All scores should match the report data exactly.

## Features

### Overview Page
- Bar charts comparing all countries
- Category-level comparisons
- Interactive heatmap visualization
- Score summary table

### Country Details Page
- Detailed tables with Value, Normalized, Weight, and Score columns
- Category breakdown charts for each country
- Matches report Appendix layout

### Criteria Structure Page
- Complete criteria hierarchy
- All weights and directions
- Expandable sections by category

## Project Structure

```
criteria_market_analysis/
├── app/
│   ├── config.py          # Data model with criteria definitions
│   ├── main_new.py        # Updated UI (recommended)
│   ├── main.py            # Original UI (still available)
│   ├── data_model.py      # Data operations and CRUD
│   ├── scoring.py         # Normalization and scoring logic
│   ├── plots.py           # Visualization functions
│   └── io_utils.py        # CSV I/O utilities
├── data/
│   ├── country_scores_new.csv  # Current report data
│   └── country_values.csv      # Original data format
├── tests/
│   ├── test_data_model.py
│   ├── test_scoring.py
│   └── test_io_utils.py
├── pyproject.toml         # Project configuration
├── uv.lock               # Dependency lockfile
├── .venv/                # Virtual environment (auto-created)
├── start_app_new.sh      # Launch script (current version)
├── start_app.sh          # Launch script (original version)
└── README.md             # This file
```

## Data Model

### Country Scores

The application includes data for four countries:

- **Greece**: 377.38
- **Finland**: 323.71
- **Bulgaria**: 318.41
- **Portugal**: 248.56

### Criteria Structure

The evaluation framework includes 25 sub-criteria organized into 5 categories:

| Category                            | Weight | Sub-Criteria |
| ----------------------------------- | ------ | ------------ |
| Market opportunity and dynamics     | 32%    | 5            |
| Regulatory and policy environment   | 13%    | 3            |
| Grid access and infrastructure      | 16%    | 10           |
| Economic and financial environment  | 13%    | 4            |
| Competitive and strategic landscape | 26%    | 3            |

#### Market Opportunity and Dynamics (32%)
- Market price volatility
- Multi-market structure
- Market size and growth potential
- Revenue stacking potential
- Market maturity and saturation

#### Regulatory and Policy Environment (13%)
- Market access and ease of entry
- Regulation schemes and incentives
- Regulatory stability

#### Grid Access and Infrastructure (16%)
- Grid connection process and timeline
- Infrastructure quality and reliability
- Grid stability and frequency regulation
- Congestion management
- Energy mix diversity
- Renewable energy share
- Curtailment rates
- Co-location opportunities
- Transmission capacity
- Interconnection quality

#### Economic and Financial Environment (13%)
- CAPEX and OPEX
- Economic environment
- Financing environment
- Cost trends

#### Competitive and Strategic Landscape (26%)
- Competition and market concentration
- Revenue transparency
- Business ecosystem

### Data Format

Country values are stored in CSV format with the following structure:

- **country**: Country name
- **category**: High-level category name
- **criterion**: Criterion name
- **subcriterion**: Short label for the sub-criterion
- **value**: Numeric value
- **normalized**: Normalized value (0-1 scale)
- **score**: Weighted score contribution
- **weight**: Weight for the criterion
- **unit**: Unit of measurement
- **direction**: "higher_is_better" or "lower_is_better"

## Development

### Install Dependencies

```bash
uv sync
```

### Run Tests

```bash
uv run pytest tests/              # Unit tests
uv run python test_new_model.py   # Comprehensive validation
uv run python verify_scores.py   # Quick score check
```

### Add a Dependency

Edit `pyproject.toml`:

```toml
dependencies = [
    "streamlit>=1.28.0",
    "new-package>=1.0.0",  # Add here
]
```

Then run:

```bash
uv sync
```

### Add a Country

Edit `app/config.py` and add to the `COUNTRY_SCORES` dictionary:

```python
COUNTRY_SCORES = {
    # ... existing countries ...
    "NewCountry": {
        "marketPriceVolatility": SubCriterionScore(
            value=..., normalized=..., score=...
        ),
        # ... all other sub-criteria ...
    }
}
```

Run verification to ensure data integrity:

```bash
uv run python test_new_model.py
```

## Architecture

### Module Responsibilities

**config.py**
- Defines the complete criteria hierarchy
- Stores country score data
- Provides utility functions for accessing criteria metadata
- Single source of truth for evaluation framework

**data_model.py**
- `DataModel` class handles all data operations
- CSV loading and saving with validation
- CRUD operations for countries and values
- Implements long-table data format

**scoring.py**
- `ScoreCalculator` class provides scoring methods
- Min-max normalization with direction respect
- Hierarchical weighted aggregation (criterion × category weights)
- Designed for extensibility

**Scoring Formula**

For each country, the overall score is calculated as:

```
Score = Σ(normalized_value × criterion_weight × category_weight)
```

Where:
- `normalized_value`: Min-max normalized value in [0, 1], direction-aware
- `criterion_weight`: Weight for the specific criterion
- `category_weight`: Weight for the parent category
- Sum is over all enabled criteria

**plots.py**
- Pure visualization functions using Plotly
- Radar charts, bar charts, heatmaps
- All charts are interactive with hover tooltips

**io_utils.py**
- Safe CSV read/write operations
- Data validation utilities
- Directory creation helpers

**main_new.py** (current version)
- Streamlit application entry point
- Three-tab UI: Overview, Country Details, Criteria Structure
- Pre-calculated scores from report data

**main.py** (original version)
- Dynamic weight adjustment interface
- Real-time score recalculation
- Data editing and CRUD operations

### Design Principles

1. **Separation of Concerns**: Core logic (data, scoring) is independent of UI layer
2. **Extensibility**: Easy to add new normalization methods, scoring algorithms, or visualizations
3. **Testability**: Business logic is fully testable without UI dependencies
4. **Maintainability**: Clear module boundaries and single responsibilities

## Testing

Run the test suite with pytest:

```bash
pytest tests/
```

Run with coverage:

```bash
pytest --cov=app tests/
```

The test suite covers:
- Data loading and saving operations
- Normalization correctness (both directions)
- Weighted score calculation
- Edge cases (NaN values, identical values, single values)

Expected output from comprehensive validation:

```
Category weights sum to 100%
All countries have complete data
All totals match report data exactly
```

## Two Application Versions

### Current Version (Recommended)

- **File**: `app/main_new.py`
- **Run**: `./start_app_new.sh`
- **Features**: Exact report data, pre-calculated scores, three-tab interface

### Original Version

- **File**: `app/main.py`
- **Run**: `./start_app.sh`
- **Features**: Flexible weights, dynamic normalization, data editing, CRUD operations

Both versions coexist and work independently.

## Customization

### Change Visualizations

Edit `app/main_new.py` - all chart functions are clearly separated:
- `render_comparison_chart()`
- `render_category_comparison()`
- `render_heatmap()`
- `render_country_scores_table()`

### Modify Criteria

Edit `app/config.py`:
- Update `CATEGORIES` structure
- Modify weights
- Change sub-criterion definitions

### Update Country Scores

Edit `app/config.py`:
- Modify `COUNTRY_SCORES` dictionary
- Run `uv run python test_new_model.py` to verify

## Performance

With uv, dependency operations are significantly faster:
- Fresh install: ~4s (vs ~60s with pip)
- Update deps: ~2s (vs ~30s with pip)
- 15x speedup on average

## Troubleshooting

### uv not found

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
export PATH="$HOME/.local/bin:$PATH"
```

### App won't start

```bash
uv sync --reinstall
uv run streamlit run app/main_new.py
```

### Scores don't match

```bash
uv run python test_new_model.py
```

Check the output for specific mismatches.

### Dependencies not resolving

```bash
rm -rf .venv uv.lock
uv sync
```

## Future Extensibility

The codebase is designed to easily support:

### Named Scenarios
Store multiple weight configurations as named scenarios (e.g., "Conservative", "Aggressive Growth")

Implementation: Extend `ScoreCalculator` to accept scenario objects with preset weights.

### Non-Numeric Criteria
Support categorical or qualitative data for ML-based evaluation

Implementation: Add new data types in `config.py`, extend normalization methods in `scoring.py`

### API Integration
Replace manual data entry with automated data fetching from market APIs

Implementation: Add new functions in `io_utils.py` or create new `api_client.py` module

### Alternative Aggregation Methods
Implement TOPSIS, AHP, or other MCDA methods

Implementation: Add new methods to `ScoreCalculator` class, inherit from base interface

### Time Series Analysis
Track how country scores evolve over time

Implementation: Extend data model to support historical data, add time-series visualizations

## Resources

- **Streamlit**: https://streamlit.io
- **Plotly**: https://plotly.com/python/
- **uv**: https://docs.astral.sh/uv/
- **Python Packaging**: https://packaging.python.org/

## License

This project is developed for internal use by project teams.

## Contributing

For questions or issues:
1. Check existing documentation
2. Run verification tests
3. Review inline code comments
4. Contact the development team

## Version History

**Version 2.0**
- Exact report data integration
- All scores match Appendix tables
- Migrated to uv for speed (10-100x faster)
- Modern Python packaging with pyproject.toml
- Comprehensive test suite
- Detailed documentation
- Backwards compatible with original version

**Version 1.0**
- Initial implementation
- Dynamic weight adjustment
- Interactive data editing
- Multiple visualization types

---

**Current Version**: 2.0.0
**Last Updated**: December 2024
**Python**: >=3.9
**Package Manager**: uv
