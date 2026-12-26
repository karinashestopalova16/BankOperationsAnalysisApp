import json

import pandas as pd
import pytest

from src.services import get_profitable_categories, simple_search


# создаем тестовую таблицу с банковскими операциями
@pytest.fixture
def operations() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "Дата операции": [
                "15.12.2026 10:30:00",
                "20.12.2026 14:15:00",
                "21.12.2026 09:00:00",
                "10.11.2026 12:00:00",
                "22.12.2026 16:00:00",
                "23.12.2026 11:00:00",
            ],
            "Дата платежа": [
                "15.12.2026",
                "20.12.2026",
                "21.12.2026",
                "10.11.2026",
                "22.12.2026",
                "23.12.2026",
            ],
            "Статус": [
                "OK",
                "OK",
                "OK",
                "OK",
                "FAILED",
                "OK",
            ],
            "Сумма платежа": [
                -10000,
                -5000,
                2000,
                -3000,
                -4000,
                -2000,
            ],
            "Категория": [
                "Супермаркеты",
                "Рестораны",
                "Пополнение",
                "Транспорт",
                "Супермаркеты",
                None,
            ],
        }
    )


def test_get_profitable_categories(operations: pd.DataFrame) -> None:
    """Тест корректности расчета кешбэка по категориям"""

    result = get_profitable_categories(operations, 2026, 12)

    assert result == {
        "Супермаркеты": 500,
        "Рестораны": 250,
    }


def test_get_profitable_categories_without_expenses(operations: pd.DataFrame) -> None:
    """Тест неучета пополнений и других доходных операций при расчете кешбэка"""

    result = get_profitable_categories(operations, 2026, 12)

    assert "Пополнение" not in result


def test_get_profitable_categories_filter_by_month(operations: pd.DataFrame) -> None:
    """Тест проверки фильтрации по выбранному месяцу"""

    result = get_profitable_categories(operations, 2026, 11)

    assert result == {
        "Транспорт": 150,
    }


def test_get_profitable_categories_ignore_failed_ones(operations: pd.DataFrame) -> None:
    """Тест неучета неуспешных операций при расчете кешбэка"""

    result = get_profitable_categories(operations, 2026, 12)

    assert result == {
        "Супермаркеты": 500,
        "Рестораны": 250,
    }


def test_get_profitable_categories_ignore_empty_categories(operations: pd.DataFrame) -> None:
    """Тест неучета операций без категории при расчете кешбэка"""

    result = get_profitable_categories(operations, 2026, 12)

    assert None not in result


def test_get_profitable_categories_missing_columns(operations: pd.DataFrame) -> None:
    """Тест проверки обработки таблицы с отсутствием нужных столбцов"""

    data = pd.DataFrame(
        {
            "Дата операции": ["15.12.2026 10:30:00"],
            "Статус": "OK",
            "Сумма платежа": [-10000],
        }
    )

    with pytest.raises(ValueError):
        get_profitable_categories(data, 2026, 12)


def test_simple_search() -> None:
    """Тест поиска операций по описанию и категории"""

    operations = pd.DataFrame(
        {
            "Дата операции": [
                "01.12.2026",
                "02.12.2026",
                "03.12.2026",
                "04.12.2026",
            ],
            "Описание": [
                "Покупка кофе",
                "Покупка продуктов",
                "Кофе в кафе",
                "Покупка чая",
            ],
            "Категория": [
                "Рестораны",
                "Кофе",
                "Кафе",
                "Продукты",
            ],
            "Сумма платежа": [-150, -500, -250, -100],
            "Валюта платежа": ["RUB", "RUB", "RUB", "RUB"],
        }
    )

    result = simple_search(operations, "кофе")

    result = json.loads(result)

    assert len(result) == 3
    assert result[0]["Описание"] == "Покупка кофе"
    assert result[1]["Категория"] == "Кофе"
    assert result[2]["Описание"] == "Кофе в кафе"


def test_simple_search_missing_columns() -> None:
    """Тест функции поиска по описанию или категории при отсутствии необходимых столбцов"""

    operations = pd.DataFrame(
        {
            "Описание": ["Покупка кофе"],
        }
    )

    with pytest.raises(
        ValueError,
        match="В таблице отсутствуют необходимые данные.",
    ):
        simple_search(operations, "кофе")
