"""Tests for I/O utilities."""

import pytest
import pandas as pd
from pathlib import Path
import tempfile
import os

from app.io_utils import read_csv_safe, write_csv_safe, validate_long_table_columns


def test_read_csv_safe_nonexistent_file():
    """Test reading a file that doesn't exist returns None."""
    result = read_csv_safe("/nonexistent/path/file.csv")
    assert result is None


def test_read_csv_safe_existing_file():
    """Test reading an existing CSV file."""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
        f.write("col1,col2\n")
        f.write("val1,val2\n")
        temp_path = f.name

    try:
        df = read_csv_safe(temp_path)
        assert df is not None
        assert len(df) == 1
        assert list(df.columns) == ['col1', 'col2']
    finally:
        os.unlink(temp_path)


def test_write_csv_safe():
    """Test writing a DataFrame to CSV."""
    df = pd.DataFrame({'a': [1, 2], 'b': [3, 4]})

    with tempfile.TemporaryDirectory() as tmpdir:
        file_path = Path(tmpdir) / "test.csv"
        write_csv_safe(df, str(file_path))

        assert file_path.exists()

        df_read = pd.read_csv(file_path)
        assert len(df_read) == 2
        assert list(df_read.columns) == ['a', 'b']


def test_write_csv_safe_creates_directories():
    """Test that write_csv_safe creates parent directories."""
    df = pd.DataFrame({'a': [1]})

    with tempfile.TemporaryDirectory() as tmpdir:
        nested_path = Path(tmpdir) / "nested" / "dir" / "test.csv"
        write_csv_safe(df, str(nested_path))

        assert nested_path.exists()


def test_validate_long_table_columns_valid():
    """Test validation of valid long-table format."""
    df = pd.DataFrame({
        'country': ['A'],
        'category': ['Cat'],
        'criterion': ['Crit'],
        'subcriterion': ['Sub'],
        'value': [1.0],
        'unit': ['score'],
        'direction': ['higher_is_better'],
        'extra': ['ok']
    })

    assert validate_long_table_columns(df) is True


def test_validate_long_table_columns_invalid():
    """Test validation rejects missing required columns."""
    df = pd.DataFrame({
        'country': ['A'],
        'value': [1.0]
    })

    assert validate_long_table_columns(df) is False
