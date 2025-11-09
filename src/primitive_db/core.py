"""Core database logic for table management."""

VALID_TYPES = {"int", "str", "bool"}


def create_table(metadata, table_name, columns):
    """
    Create a new table with specified columns.

    Args:
        metadata: Current database metadata dictionary
        table_name: Name of the table to create
        columns: List of column definitions in format "name:type"

    Returns:
        Updated metadata dictionary or None if error occurred
    """
    # Check if table already exists
    if table_name in metadata:
        print(f'Ошибка: Таблица "{table_name}" уже существует.')
        return None

    # Parse columns
    parsed_columns = {}

    # Add ID column automatically
    parsed_columns["ID"] = "int"

    # Parse user-provided columns
    for col in columns:
        if ":" not in col:
            print(f"Некорректное значение: {col}. Попробуйте снова.")
            return None

        col_name, col_type = col.split(":", 1)

        if col_type not in VALID_TYPES:
            print(f"Некорректное значение: {col}. Попробуйте снова.")
            return None

        parsed_columns[col_name] = col_type

    # Add table to metadata
    metadata[table_name] = parsed_columns

    # Print success message
    columns_str = ", ".join(
        [f"{name}:{type_}" for name, type_ in parsed_columns.items()]
    )
    print(f'Таблица "{table_name}" успешно создана со столбцами: {columns_str}')

    return metadata


def drop_table(metadata, table_name):
    """
    Delete a table from the database.

    Args:
        metadata: Current database metadata dictionary
        table_name: Name of the table to delete

    Returns:
        Updated metadata dictionary or None if error occurred
    """
    # Check if table exists
    if table_name not in metadata:
        print(f'Ошибка: Таблица "{table_name}" не существует.')
        return None

    # Remove table from metadata
    del metadata[table_name]

    print(f'Таблица "{table_name}" успешно удалена.')

    return metadata


def list_tables(metadata):
    """
    Display all existing tables.

    Args:
        metadata: Current database metadata dictionary
    """
    if not metadata:
        print("Нет созданных таблиц.")
    else:
        for table_name in metadata:
            print(f"- {table_name}")
