#!/bin/bash

# Start script for Critera Market Analysis Evaluation App (Updated Version)
# Uses uv for fast dependency management

# Set the script directory as working directory
cd "$(dirname "$0")"

# Check if uv is installed
if ! command -v uv &> /dev/null; then
    echo "Error: uv is not installed"
    echo "Install it with: curl -LsSf https://astral.sh/uv/install.sh | sh"
    exit 1
fi

# Check Python version
PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
echo "Using Python version: $PYTHON_VERSION"

# Sync dependencies using uv (creates/updates .venv automatically)
echo "Syncing dependencies with uv..."
uv sync

# Run the new Streamlit app with updated data model
echo "Starting Streamlit application (Updated with PDF report data)..."
uv run streamlit run app/main_new.py
