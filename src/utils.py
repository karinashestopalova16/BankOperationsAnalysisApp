import json
from typing import Any

import pandas as pd


def load_operations(file_path: str) -> pd.DataFrame:
    """Функция, которая принимает путь к excel-файлу и возвращает данные в виде DataFrame"""
    try:
        operations = pd.read_excel(file_path)
        return operations
    except FileNotFoundError:
        raise FileNotFoundError(f"Файл не найден по заданному пути: {file_path}.")


def load_user_settings(file_path: str = "user_settings.json") -> dict[str, Any]:
    """Функция, которая загружает пользовательские настройки из JSON-файла"""
    with open(file_path, "r", encoding="utf-8") as file:
        settings = json.load(file)

    if not isinstance(settings, dict):
        raise ValueError("Файл пользовательских настроек должен быть в формате JSON")

    return settings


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
