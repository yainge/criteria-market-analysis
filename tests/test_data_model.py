"""Tests for data model operations."""

import pytest
import pandas as pd
import numpy as np
from pathlib import Path
import tempfile

from app.data_model import DataModel, CountryValue


@pytest.fixture
def temp_data_file():
    """Create a temporary data file for testing."""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
        f.write("country,category,criterion,subcriterion,value,unit,direction,year,source\n")
        f.write("TestCountry,TestCat,TestCrit,test_sub,5.0,score,higher_is_better,2024,test\n")
        temp_path = f.name

    yield temp_path

    # Cleanup
    Path(temp_path).unlink(missing_ok=True)


@pytest.fixture
def empty_data_file():
    """Create a temporary empty data file."""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
        temp_path = f.name

    yield temp_path

    Path(temp_path).unlink(missing_ok=True)


def test_load_existing_data(temp_data_file):
    """Test loading data from existing CSV."""
    model = DataModel(temp_data_file)

    assert model.df is not None
    assert len(model.df) == 1
    assert 'TestCountry' in model.get_countries()


def test_load_nonexistent_creates_empty(empty_data_file):
    """Test loading from nonexistent file creates empty DataFrame."""
    # Remove the file first
    Path(empty_data_file).unlink()

    model = DataModel(empty_data_file)

    assert model.df is not None
    assert len(model.df) == 0
    assert len(model.get_countries()) == 0


def test_get_countries(temp_data_file):
    """Test retrieving list of countries."""
    model = DataModel(temp_data_file)

    countries = model.get_countries()
    assert isinstance(countries, list)
    assert 'TestCountry' in countries


def test_get_country_data(temp_data_file):
    """Test retrieving data for a specific country."""
    model = DataModel(temp_data_file)

    data = model.get_country_data('TestCountry')
    assert len(data) == 1
    assert data.iloc[0]['value'] == 5.0


def test_add_country_new(temp_data_file):
    """Test adding a new country."""
    model = DataModel(temp_data_file)

    initial_count = len(model.df)
    model.add_country('NewCountry')

    assert 'NewCountry' in model.get_countries()
    assert len(model.df) > initial_count

    # Check that all criteria are added
    new_country_data = model.get_country_data('NewCountry')
    assert len(new_country_data) == 27  # Total number of sub-criteria


def test_add_country_duplicate_raises_error(temp_data_file):
    """Test that adding a duplicate country raises ValueError."""
    model = DataModel(temp_data_file)

    with pytest.raises(ValueError, match="already exists"):
        model.add_country('TestCountry')


def test_update_value(temp_data_file):
    """Test updating a value for a country-criterion combination."""
    model = DataModel(temp_data_file)

    model.update_value(
        'TestCountry',
        'TestCat',
        'TestCrit',
        'test_sub',
        value=10.0,
        source='updated'
    )

    data = model.get_country_data('TestCountry')
    assert data.iloc[0]['value'] == 10.0
    assert data.iloc[0]['source'] == 'updated'


def test_save_and_reload(temp_data_file):
    """Test saving data and reloading it."""
    model = DataModel(temp_data_file)
    model.update_value('TestCountry', 'TestCat', 'TestCrit', 'test_sub', value=15.0)
    model.save_data()

    # Reload
    model2 = DataModel(temp_data_file)
    data = model2.get_country_data('TestCountry')
    assert data.iloc[0]['value'] == 15.0


def test_get_values_for_countries(temp_data_file):
    """Test getting values for multiple countries."""
    model = DataModel(temp_data_file)
    model.add_country('Country2')

    df = model.get_values_for_countries(['TestCountry', 'Country2'])
    countries = df['country'].unique()

    assert 'TestCountry' in countries
    assert 'Country2' in countries


def test_delete_country(temp_data_file):
    """Test deleting a country."""
    model = DataModel(temp_data_file)

    model.delete_country('TestCountry')
    assert 'TestCountry' not in model.get_countries()
    assert len(model.df) == 0
