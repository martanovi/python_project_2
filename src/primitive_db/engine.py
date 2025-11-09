"""Engine for database command parsing and execution."""
import shlex

import prompt

from src.primitive_db.core import create_table, drop_table, list_tables
from src.primitive_db.utils import load_metadata, save_metadata

METADATA_FILE = "db_meta.json"


def print_help():
    """Print the help message for database commands."""
    print("\n***Процесс работы с таблицей***")
    print("Функции:")
    print("<command> create_table <имя_таблицы> <столбец1:тип> .. - создать таблицу")
    print("<command> list_tables - показать список всех таблиц")
    print("<command> drop_table <имя_таблицы> - удалить таблицу")
    print("\nОбщие команды:")
    print("<command> exit - выход из программы")
    print("<command> help - справочная информация\n")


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

        # Parse command and arguments
        try:
            args = shlex.split(user_input)
        except ValueError as e:
            print(f"Ошибка парсинга команды: {e}")
            continue

        if not args:
            continue

        command = args[0]

        # Handle commands
        if command == "exit":
            print("Выход из программы.")
            break

        elif command == "help":
            print_help()

        elif command == "create_table":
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

        elif command == "drop_table":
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

        elif command == "list_tables":
            list_tables(metadata)

        else:
            print(f"Функции {command} нет. Попробуйте снова.")
