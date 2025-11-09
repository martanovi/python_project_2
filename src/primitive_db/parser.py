"""Parser functions for SQL-like commands."""
import re


def parse_values(values_str):
    """
    Parse values from INSERT command.
    Expects format: (value1, value2, value3)

    Args:
        values_str: String with values in parentheses

    Returns:
        List of values or None if parsing fails
    """
    # Remove parentheses
    values_str = values_str.strip()
    if not values_str.startswith("(") or not values_str.endswith(")"):
        return None

    values_str = values_str[1:-1]

    # Parse values considering quoted strings
    values = []
    current_value = ""
    in_quotes = False
    quote_char = None

    for char in values_str:
        if char in ('"', "'") and not in_quotes:
            in_quotes = True
            quote_char = char
        elif char == quote_char and in_quotes:
            in_quotes = False
            quote_char = None
        elif char == "," and not in_quotes:
            values.append(current_value.strip().strip('"').strip("'"))
            current_value = ""
        else:
            current_value += char

    # Add the last value
    if current_value:
        values.append(current_value.strip().strip('"').strip("'"))

    return values


def parse_where_clause(where_str, metadata, table_name):
    """
    Parse WHERE clause.
    Expects format: column = value

    Args:
        where_str: String with WHERE condition
        metadata: Database metadata to get column types
        table_name: Name of the table

    Returns:
        Dictionary with column-value pairs or None if parsing fails
    """
    # Parsing for column = value
    match = re.match(r"(\w+)\s*=\s*(.+)", where_str.strip())
    if not match:
        return None

    column = match.group(1)
    value_str = match.group(2).strip()

    # Get column type from metadata
    if table_name not in metadata or column not in metadata[table_name]:
        print(f'Ошибка: Столбец "{column}" не существует в таблице "{table_name}".')
        return None

    col_type = metadata[table_name][column]

    # Parse value based on type
    value = parse_value(value_str, col_type)
    if value is None:
        print(f"Некорректное значение: {value_str}. Попробуйте снова.")
        return None

    return {column: value}


def parse_set_clause(set_str, metadata, table_name):
    """
    Parse SET clause.
    Expects format: column = value

    Args:
        set_str: String with SET clause
        metadata: Database metadata to get column types
        table_name: Name of the table

    Returns:
        Dictionary with column-value pairs or None if parsing fails
    """
    # Simple parsing for column = value
    match = re.match(r"(\w+)\s*=\s*(.+)", set_str.strip())
    if not match:
        return None

    column = match.group(1)
    value_str = match.group(2).strip()

    # Get column type from metadata
    if table_name not in metadata or column not in metadata[table_name]:
        print(f'Ошибка: Столбец "{column}" не существует в таблице "{table_name}".')
        return None

    col_type = metadata[table_name][column]

    # Parse value based on type
    value = parse_value(value_str, col_type)
    if value is None:
        print(f"Некорректное значение: {value_str}. Попробуйте снова.")
        return None

    return {column: value}


def parse_value(value_str, expected_type):
    """
    Parse a single value based on expected type.

    Args:
        value_str: String representation of value
        expected_type: Expected type ('int', 'str', 'bool')

    Returns:
        Parsed value or None if parsing fails
    """
    value_str = value_str.strip().strip('"').strip("'")

    try:
        if expected_type == "int":
            return int(value_str)
        elif expected_type == "str":
            return str(value_str)
        elif expected_type == "bool":
            if value_str.lower() in ("true", "1"):
                return True
            elif value_str.lower() in ("false", "0"):
                return False
            else:
                return None
        else:
            return None
    except (ValueError, TypeError):
        return None
