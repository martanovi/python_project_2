"""Decorators for database operations."""
import time
from functools import wraps


def handle_db_errors(func):
    """
    Decorator to handle common database errors.

    Catches and handles:
    - FileNotFoundError: Missing data files
    - KeyError: Missing tables or columns
    - ValueError: Data validation errors
    - Other exceptions: Unexpected errors
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except FileNotFoundError:
            print(
                "Ошибка: Файл данных не найден. "
                "Возможно, база данных не инициализирована."
            )
            return None
        except KeyError as e:
            print(f"Ошибка: Таблица или столбец {e} не найден.")
            return None
        except ValueError as e:
            print(f"Ошибка валидации: {e}")
            return None
        except Exception as e:
            print(f"Произошла непредвиденная ошибка: {e}")
            return None
    return wrapper


def confirm_action(action_name):
    """
    Decorator factory for confirming dangerous operations.

    Args:
        action_name: Description of the action being performed

    Returns:
        Decorator that prompts for confirmation before executing
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            response = input(
                f'Вы уверены, что хотите выполнить "{action_name}"? [y/n]: '
            )
            if response.lower() != "y":
                print("Операция отменена.")
                return None
            return func(*args, **kwargs)
        return wrapper
    return decorator


def log_time(func):
    """
    Decorator to measure and log execution time of a function.

    Prints the execution time in seconds with 3 decimal places.
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        start_time = time.monotonic()
        result = func(*args, **kwargs)
        end_time = time.monotonic()
        execution_time = end_time - start_time
        print(f"Функция {func.__name__} выполнилась за {execution_time:.3f} секунд.")
        return result
    return wrapper


def create_cacher():
    """
    Create a caching function with closure.

    Returns:
        cache_result: Function that caches results by key
    """
    cache = {}

    def cache_result(key, value_func):
        """
        Get or compute and cache a result.

        Args:
            key: Cache key (should be hashable)
            value_func: Function to compute value if not in cache

        Returns:
            Cached or newly computed value
        """
        if key in cache:
            print(f"[Cache hit] Используется кэшированный результат для: {key}")
            return cache[key]

        print(f"[Cache miss] Вычисление результата для: {key}")
        result = value_func()
        cache[key] = result
        return result

    def clear_cache():
        """Clear all cached results."""
        cache.clear()
        print("[Cache] Кэш очищен.")

    # Attach clear_cache as an attribute
    cache_result.clear = clear_cache

    return cache_result
