"""Core database logic for table management."""
from src.primitive_db.decorators import confirm_action, handle_db_errors, log_time

VALID_TYPES = {"int", "str", "bool"}


def validate_and_cast_value(value, expected_type):
    """
    Validate and cast a value to the expected type.

    Args:
        value: Value to validate
        expected_type: Expected type as string ('int', 'str', 'bool')

    Returns:
        Casted value or None if validation fails
    """
    if expected_type == "int":
        try:
            return int(value)
        except (ValueError, TypeError):
            return None
    elif expected_type == "str":
        return str(value)
    elif expected_type == "bool":
        if isinstance(value, bool):
            return value
        if isinstance(value, str):
            if value.lower() in ("true", "1"):
                return True
            elif value.lower() in ("false", "0"):
                return False
        return None
    else:
        return None


@handle_db_errors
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


@confirm_action("удаление таблицы")
@handle_db_errors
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


@log_time
@handle_db_errors
def insert(metadata, table_name, values, table_data):
    """
    Insert a new record into a table.

    Args:
        metadata: Current database metadata dictionary
        table_name: Name of the table
        values: List of values to insert (without ID)
        table_data: Current table data

    Returns:
        Updated table data or None if error occurred
    """
    # Check if table exists
    if table_name not in metadata:
        raise KeyError(f'Таблица "{table_name}"')

    table_schema = metadata[table_name]
    columns = list(table_schema.keys())

    # Check if correct number of values provided (excluding ID)
    if len(values) != len(columns) - 1:
        raise ValueError(
            f"Ожидается {len(columns) - 1} значений, получено {len(values)}."
        )

    # Generate new ID
    if table_data:
        new_id = max(record["ID"] for record in table_data) + 1
    else:
        new_id = 1

    new_record = {"ID": new_id}

    # Validate and add values
    for i, col_name in enumerate(columns[1:]):  # Skip ID column
        expected_type = table_schema[col_name]
        value = validate_and_cast_value(values[i], expected_type)

        if value is None:
            raise ValueError(
                f"Некорректное значение: {values[i]} для типа {expected_type}."
            )

        new_record[col_name] = value

    table_data.append(new_record)
    print(f'Запись с ID={new_id} успешно добавлена в таблицу "{table_name}".')

    return table_data


@log_time
def select(table_data, where_clause=None):
    """
    Select records from table data.

    Args:
        table_data: Current table data
        where_clause: Dictionary with column-value pairs for filtering

    Returns:
        List of matching records
    """
    if where_clause is None:
        return table_data

    result = []
    for record in table_data:
        match = True
        for col, value in where_clause.items():
            if col not in record or record[col] != value:
                match = False
                break
        if match:
            result.append(record)

    return result


@handle_db_errors
def update(table_data, set_clause, where_clause):
    """
    Update records in table data.

    Args:
        table_data: Current table data
        set_clause: Dictionary with column-value pairs to update
        where_clause: Dictionary with column-value pairs for filtering

    Returns:
        Tuple of (updated_table_data, list_of_updated_ids) or (None, []) if error
    """
    updated_ids = []

    for record in table_data:
        # Check if record matches WHERE clause
        match = True
        for col, value in where_clause.items():
            if col not in record or record[col] != value:
                match = False
                break

        if match:
            # Update the record
            for col, value in set_clause.items():
                record[col] = value
            updated_ids.append(record["ID"])

    return table_data, updated_ids


@confirm_action("удаление записей")
@handle_db_errors
def delete(table_data, where_clause):
    """
    Delete records from table data.

    Args:
        table_data: Current table data
        where_clause: Dictionary with column-value pairs for filtering

    Returns:
        Tuple of (updated_table_data, list_of_deleted_ids)
    """
    deleted_ids = []
    remaining_records = []

    for record in table_data:
        # Check if record matches WHERE clause
        match = True
        for col, value in where_clause.items():
            if col not in record or record[col] != value:
                match = False
                break

        if match:
            deleted_ids.append(record["ID"])
        else:
            remaining_records.append(record)

    return remaining_records, deleted_ids


@handle_db_errors
def info(metadata, table_name, table_data):
    """
    Display information about a table.

    Args:
        metadata: Current database metadata dictionary
        table_name: Name of the table
        table_data: Current table data
    """
    if table_name not in metadata:
        raise KeyError(f'Таблица "{table_name}"')

    table_schema = metadata[table_name]
    columns_str = ", ".join(
        [f"{name}:{type_}" for name, type_ in table_schema.items()]
    )

    print(f"Таблица: {table_name}")
    print(f"Столбцы: {columns_str}")
    print(f"Количество записей: {len(table_data)}")
