"""Utility functions for file operations and metadata management."""
import json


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
