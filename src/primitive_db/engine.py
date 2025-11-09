"""Engine for database command parsing and execution."""
import shlex

import prompt
from prettytable import PrettyTable

from src.primitive_db.core import (
    create_table,
    delete,
    drop_table,
    info,
    insert,
    list_tables,
    select,
    update,
)
from src.primitive_db.parser import (
    parse_set_clause,
    parse_values,
    parse_where_clause,
)
from src.primitive_db.utils import (
    load_metadata,
    load_table_data,
    save_metadata,
    save_table_data,
)

METADATA_FILE = "db_meta.json"


def print_help():
    """Print the help message for database commands."""
    print("\n***Операции с данными***")
    print("Функции:")
    print(
        "<command> insert into <имя_таблицы> values (<значение1>, ...) "
        "- создать запись"
    )
    print(
        "<command> select from <имя_таблицы> where <столбец> = <значение> "
        "- прочитать записи по условию"
    )
    print("<command> select from <имя_таблицы> - прочитать все записи")
    print(
        "<command> update <имя_таблицы> set <столбец> = <значение> "
        "where <столбец> = <значение> - обновить запись"
    )
    print(
        "<command> delete from <имя_таблицы> where <столбец> = <значение> "
        "- удалить запись"
    )
    print("<command> info <имя_таблицы> - вывести информацию о таблице")
    print("\nУправление таблицами:")
    print(
        "<command> create_table <имя_таблицы> <столбец1:тип> .. "
        "- создать таблицу"
    )
    print("<command> list_tables - показать список всех таблиц")
    print("<command> drop_table <имя_таблицы> - удалить таблицу")
    print("\nОбщие команды:")
    print("<command> exit - выход из программы")
    print("<command> help - справочная информация\n")


def display_table(records, metadata, table_name):
    """
    Display records in a pretty table format.

    Args:
        records: List of records to display
        metadata: Database metadata
        table_name: Name of the table
    """
    if not records:
        print("Записей не найдено.")
        return

    # Get column names from metadata
    columns = list(metadata[table_name].keys())

    # Create PrettyTable
    table = PrettyTable()
    table.field_names = columns

    # Add rows
    for record in records:
        row = [record.get(col, "") for col in columns]
        table.add_row(row)

    print(table)


def run():
    """Main database loop that handles user commands."""
    print("DB project is running!")
    print_help()

    while True:
        # Load current metadata
        metadata = load_metadata(METADATA_FILE)

        # Get user input
        try:
            user_input = prompt.string(">>>Введите команду: ")
        except (KeyboardInterrupt, EOFError):
            print("\nВыход из программы.")
            break

        # Skip empty input
        if not user_input.strip():
            continue

        # Handle multi-word commands
        user_input_lower = user_input.lower()

        # Handle EXIT command
        if user_input_lower == "exit":
            print("Выход из программы.")
            break

        # Handle HELP command
        elif user_input_lower == "help":
            print_help()

        # Handle INSERT INTO command
        elif user_input_lower.startswith("insert into"):
            try:
                # Parse: insert into <table> values (...)
                match = user_input.split(None, 2)
                if len(match) < 3:
                    print("Некорректный синтаксис команды. Попробуйте снова.")
                    continue

                rest = match[2]  # Everything after "insert into"

                # Find "values"
                values_idx = rest.lower().find("values")
                if values_idx == -1:
                    print("Некорректный синтаксис команды. Попробуйте снова.")
                    continue

                table_name = rest[:values_idx].strip()
                values_part = rest[values_idx + 6:].strip()  # Skip "values"

                # Parse values
                values = parse_values(values_part)
                if values is None:
                    print("Некорректный синтаксис значений. Попробуйте снова.")
                    continue

                # Load table data
                table_data = load_table_data(table_name)

                # Insert record
                result = insert(metadata, table_name, values, table_data)
                if result is not None:
                    save_table_data(table_name, result)

            except Exception as e:
                print(f"Ошибка: {e}")

        # Handle SELECT FROM command
        elif user_input_lower.startswith("select from"):
            try:
                # Parse: select from <table> [where <condition>]
                rest = user_input[11:].strip()  # Skip "select from"

                # Check for WHERE clause
                where_idx = rest.lower().find(" where ")
                if where_idx == -1:
                    # No WHERE clause, select all
                    table_name = rest.strip()
                    where_clause = None
                else:
                    table_name = rest[:where_idx].strip()
                    where_str = rest[where_idx + 7:].strip()  # Skip " where "
                    where_clause = parse_where_clause(where_str, metadata, table_name)
                    if where_clause is None:
                        continue

                # Check if table exists
                if table_name not in metadata:
                    print(f'Ошибка: Таблица "{table_name}" не существует.')
                    continue

                # Load table data
                table_data = load_table_data(table_name)

                # Select records
                records = select(table_data, where_clause)

                # Display results
                display_table(records, metadata, table_name)

            except Exception as e:
                print(f"Ошибка: {e}")

        # Handle UPDATE command
        elif user_input_lower.startswith("update"):
            try:
                # Parse: update <table> set <col> = <val> where <col> = <val>
                rest = user_input[6:].strip()  # Skip "update"

                # Find SET
                set_idx = rest.lower().find(" set ")
                if set_idx == -1:
                    print("Некорректный синтаксис команды. Попробуйте снова.")
                    continue

                table_name = rest[:set_idx].strip()

                # Find WHERE
                where_idx = rest.lower().find(" where ")
                if where_idx == -1:
                    print("Некорректный синтаксис команды. Попробуйте снова.")
                    continue

                set_str = rest[set_idx + 5:where_idx].strip()  # Skip " set "
                where_str = rest[where_idx + 7:].strip()  # Skip " where "

                # Check if table exists
                if table_name not in metadata:
                    print(f'Ошибка: Таблица "{table_name}" не существует.')
                    continue

                # Parse clauses
                set_clause = parse_set_clause(set_str, metadata, table_name)
                where_clause = parse_where_clause(where_str, metadata, table_name)

                if set_clause is None or where_clause is None:
                    continue

                # Load table data
                table_data = load_table_data(table_name)

                # Update records
                result, updated_ids = update(table_data, set_clause, where_clause)

                if updated_ids:
                    save_table_data(table_name, result)
                    for record_id in updated_ids:
                        print(
                            f'Запись с ID={record_id} в таблице "{table_name}" '
                            f"успешно обновлена."
                        )
                else:
                    print("Записей для обновления не найдено.")

            except Exception as e:
                print(f"Ошибка: {e}")

        # Handle DELETE FROM command
        elif user_input_lower.startswith("delete from"):
            try:
                # Parse: delete from <table> where <condition>
                rest = user_input[11:].strip()  # Skip "delete from"

                # Find WHERE
                where_idx = rest.lower().find(" where ")
                if where_idx == -1:
                    print("Некорректный синтаксис команды. Попробуйте снова.")
                    continue

                table_name = rest[:where_idx].strip()
                where_str = rest[where_idx + 7:].strip()  # Skip " where "

                # Check if table exists
                if table_name not in metadata:
                    print(f'Ошибка: Таблица "{table_name}" не существует.')
                    continue

                # Parse WHERE clause
                where_clause = parse_where_clause(where_str, metadata, table_name)
                if where_clause is None:
                    continue

                # Load table data
                table_data = load_table_data(table_name)

                # Delete records
                result, deleted_ids = delete(table_data, where_clause)

                if deleted_ids:
                    save_table_data(table_name, result)
                    for record_id in deleted_ids:
                        print(
                            f'Запись с ID={record_id} успешно удалена '
                            f'из таблицы "{table_name}".'
                        )
                else:
                    print("Записей для удаления не найдено.")

            except Exception as e:
                print(f"Ошибка: {e}")

        # Handle INFO command
        elif user_input_lower.startswith("info"):
            try:
                args = shlex.split(user_input)
                if len(args) < 2:
                    print(
                        "Некорректное значение: не указано имя таблицы. "
                        "Попробуйте снова."
                    )
                    continue

                table_name = args[1]
                table_data = load_table_data(table_name)
                info(metadata, table_name, table_data)

            except Exception as e:
                print(f"Ошибка: {e}")

        # Handle CREATE_TABLE command
        elif user_input_lower.startswith("create_table"):
            try:
                args = shlex.split(user_input)
                if len(args) < 3:
                    print(
                        "Некорректное значение: недостаточно аргументов. "
                        "Попробуйте снова."
                    )
                    continue

                table_name = args[1]
                columns = args[2:]

                result = create_table(metadata, table_name, columns)
                if result is not None:
                    save_metadata(METADATA_FILE, result)

            except Exception as e:
                print(f"Ошибка: {e}")

        # Handle DROP_TABLE command
        elif user_input_lower.startswith("drop_table"):
            try:
                args = shlex.split(user_input)
                if len(args) < 2:
                    print(
                        "Некорректное значение: не указано имя таблицы. "
                        "Попробуйте снова."
                    )
                    continue

                table_name = args[1]

                result = drop_table(metadata, table_name)
                if result is not None:
                    save_metadata(METADATA_FILE, result)

            except Exception as e:
                print(f"Ошибка: {e}")

        # Handle LIST_TABLES command
        elif user_input_lower == "list_tables":
            list_tables(metadata)

        else:
            # Unknown command
            command = user_input.split()[0] if user_input.split() else user_input
            print(f"Функции {command} нет. Попробуйте снова.")
