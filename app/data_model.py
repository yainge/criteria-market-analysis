"""Data model for country values and criteria management."""

from dataclasses import dataclass
from typing import Dict, List, Optional
import pandas as pd
import numpy as np

from app.config import get_all_sub_criteria
from app.io_utils import read_csv_safe, write_csv_safe, validate_long_table_columns


@dataclass
class CountryValue:
    """Represents a single country's value for a specific sub-criterion."""

    country: str
    category: str
    criterion: str
    subcriterion: str
    value: float
    unit: str
    direction: str
    year: Optional[int] = None
    source: Optional[str] = None


class DataModel:
    """
    Manages country data including loading, saving, and CRUD operations.

    The data is stored in long-table format where each row represents
    one country-criterion combination.
    """

    def __init__(self, data_file: str):
        """
        Initialize the data model.

        Args:
            data_file: Path to the CSV file for country values
        """
        self.data_file = data_file
        self.df: Optional[pd.DataFrame] = None
        self.load_data()

    def load_data(self) -> None:
        """Load data from CSV file, or create empty DataFrame if file doesn't exist."""
        self.df = read_csv_safe(self.data_file)
        if self.df is None:
            self.df = self._create_empty_dataframe()
        else:
            if not validate_long_table_columns(self.df):
                raise ValueError(f"Invalid data file format: {self.data_file}")
            # Ensure numeric columns are properly typed
            self.df['value'] = pd.to_numeric(self.df['value'], errors='coerce')
            if 'year' in self.df.columns:
                self.df['year'] = pd.to_numeric(self.df['year'], errors='coerce')

    def save_data(self) -> None:
        """Save current data to CSV file."""
        write_csv_safe(self.df, self.data_file)

    def _create_empty_dataframe(self) -> pd.DataFrame:
        """Create an empty DataFrame with the correct schema."""
        return pd.DataFrame(columns=[
            'country', 'category', 'criterion', 'subcriterion',
            'value', 'unit', 'direction', 'year', 'source'
        ])

    def get_countries(self) -> List[str]:
        """
        Get list of all countries in the dataset.

        Returns:
            Sorted list of unique country names
        """
        if self.df is None or len(self.df) == 0:
            return []
        return sorted(self.df['country'].unique().tolist())

    def get_country_data(self, country: str) -> pd.DataFrame:
        """
        Get all data for a specific country.

        Args:
            country: Country name

        Returns:
            DataFrame with all rows for the specified country
        """
        if self.df is None:
            return self._create_empty_dataframe()
        return self.df[self.df['country'] == country].copy()

    def add_country(self, country: str) -> None:
        """
        Add a new country with default values for all sub-criteria.

        Args:
            country: Name of the new country
        """
        if country in self.get_countries():
            raise ValueError(f"Country '{country}' already exists")

        # Create rows for all sub-criteria
        new_rows = []
        for category_name, criterion_name, sub_criterion in get_all_sub_criteria():
            new_rows.append({
                'country': country,
                'category': category_name,
                'criterion': criterion_name,
                'subcriterion': sub_criterion.short_label,
                'value': np.nan,
                'unit': sub_criterion.default_unit,
                'direction': sub_criterion.direction,
                'year': None,
                'source': None
            })

        new_df = pd.DataFrame(new_rows)
        self.df = pd.concat([self.df, new_df], ignore_index=True)

    def update_value(self, country: str, category: str, criterion: str,
                     subcriterion: str, **kwargs) -> None:
        """
        Update specific fields for a country-criterion combination.

        Args:
            country: Country name
            category: Category name
            criterion: Criterion name
            subcriterion: Sub-criterion short label
            **kwargs: Fields to update (value, unit, year, source)
        """
        mask = (
            (self.df['country'] == country) &
            (self.df['category'] == category) &
            (self.df['criterion'] == criterion) &
            (self.df['subcriterion'] == subcriterion)
        )

        for field, value in kwargs.items():
            if field in self.df.columns:
                self.df.loc[mask, field] = value

    def get_values_for_countries(self, countries: List[str]) -> pd.DataFrame:
        """
        Get all data for a subset of countries.

        Args:
            countries: List of country names

        Returns:
            DataFrame filtered to specified countries
        """
        if self.df is None or len(countries) == 0:
            return self._create_empty_dataframe()
        return self.df[self.df['country'].isin(countries)].copy()

    def get_values_by_category(self, countries: List[str], category: str) -> pd.DataFrame:
        """
        Get data for specific countries filtered by category.

        Args:
            countries: List of country names
            category: Category name to filter by

        Returns:
            DataFrame filtered by countries and category
        """
        df_filtered = self.get_values_for_countries(countries)
        return df_filtered[df_filtered['category'] == category].copy()

    def delete_country(self, country: str) -> None:
        """
        Remove all data for a specific country.

        Args:
            country: Country name to delete
        """
        if self.df is not None:
            self.df = self.df[self.df['country'] != country].copy()
