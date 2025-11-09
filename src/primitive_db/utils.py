"""Utility functions for file operations and metadata management."""
import json
import os


def load_metadata(filepath):
    """
    Load metadata from a JSON file.

    Args:
        filepath: Path to the JSON file

    Returns:
        Dictionary with metadata or empty dict if file doesn't exist
    """
    try:
        with open(filepath, "r", encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        return {}


def save_metadata(filepath, data):
    """
    Save metadata to a JSON file.

    Args:
        filepath: Path to the JSON file
        data: Dictionary to save
    """
    with open(filepath, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)


def load_table_data(table_name):
    """
    Load table data from a JSON file.

    Args:
        table_name: Name of the table

    Returns:
        List of records or empty list if file doesn't exist
    """
    os.makedirs("data", exist_ok=True)

    filepath = f"data/{table_name}.json"
    try:
        with open(filepath, "r", encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        return []


def save_table_data(table_name, data):
    """
    Save table data to a JSON file.

    Args:
        table_name: Name of the table
        data: List of records to save
    """
    os.makedirs("data", exist_ok=True)

    filepath = f"data/{table_name}.json"
    with open(filepath, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)
