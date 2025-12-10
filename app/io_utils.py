"""Utilities for CSV input/output operations."""

import pandas as pd
from pathlib import Path
from typing import Optional


def read_csv_safe(file_path: str) -> Optional[pd.DataFrame]:
    """
    Read a CSV file safely, returning None if file doesn't exist.

    Args:
        file_path: Path to the CSV file

    Returns:
        DataFrame or None if file doesn't exist
    """
    path = Path(file_path)
    if not path.exists():
        return None
    return pd.read_csv(file_path)


def write_csv_safe(df: pd.DataFrame, file_path: str) -> None:
    """
    Write a DataFrame to CSV, creating parent directories if needed.

    Args:
        df: DataFrame to write
        file_path: Target file path
    """
    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(file_path, index=False)


def validate_long_table_columns(df: pd.DataFrame) -> bool:
    """
    Validate that a DataFrame has required columns for long-table format.

    Args:
        df: DataFrame to validate

    Returns:
        True if valid, False otherwise
    """
    required_columns = {'country', 'category', 'criterion', 'subcriterion',
                       'value', 'unit', 'direction'}
    return required_columns.issubset(df.columns)
