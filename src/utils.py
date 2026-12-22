import pandas as pd


def load_operations(file_path: str) -> pd.DataFrame:
    """Функция, которая принимает путь к excel-файлу и возвращает данные в виде DataFrame"""
    try:
        operations = pd.read_excel(file_path)
        return operations
    except FileNotFoundError:
        raise FileNotFoundError(f"Файл не найден по заданному пути: {file_path}.")
