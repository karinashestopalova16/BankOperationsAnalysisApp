import pandas as pd


def load_operations(file_path: str) -> pd.DataFrame:
    """Функция, которая принимает путь к excel-файлу и возвращает данные в виде DataFrame"""
    try:
        operations = pd.read_excel(file_path)
        return operations
    except FileNotFoundError:
        raise FileNotFoundError(f"Файл не найден по заданному пути: {file_path}.")


def prepare_dates(operations: pd.DataFrame) -> pd.DataFrame:
    """Функция, которая преобразует столбцы с датой в формат datetime"""
    # создаем копию таблицы, чтобы не изменять исходные данные
    prepared_operations = operations.copy()

    # преобразуем текстовые даты в объекты даты и времени
    prepared_operations["Дата операции"] = pd.to_datetime(
        prepared_operations["Дата операции"],
        format="%d.%m.%Y %H:%M:%S",
    )

    prepared_operations["Дата платежа"] = pd.to_datetime(
        prepared_operations["Дата платежа"],
        format="%d.%m.%Y",
    )

    # возвращаем подготовленную таблицу
    return prepared_operations
