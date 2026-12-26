import json

import pandas as pd
import pytest

from src.services import get_profitable_categories, simple_search


@pytest.fixture
def operations() -> pd.DataFrame:
    """Создает тестовую таблицу с банковскими операциями."""

    return pd.DataFrame(
        {
            "Дата операции": [
                "15.12.2026 10:30:00",
                "20.12.2026 14:15:00",
                "21.12.2026 09:00:00",
                "10.11.2026 12:00:00",
                "22.12.2026 16:00:00",
                "23.12.2026 11:00:00",
                "24.12.2026 13:00:00",
            ],
            "Дата платежа": [
                "15.12.2026",
                "20.12.2026",
                "21.12.2026",
                "10.11.2026",
                "22.12.2026",
                "23.12.2026",
                "24.12.2026",
            ],
            "Статус": [
                "OK",
                "OK",
                "OK",
                "OK",
                "FAILED",
                "OK",
                "OK",
            ],
            "Сумма платежа": [
                -10000,
                -5000,
                2000,
                -3000,
                -4000,
                -2000,
                -1000,
            ],
            "Категория": [
                "Супермаркеты",
                "Рестораны",
                "Пополнение",
                "Транспорт",
                "Супермаркеты",
                None,
                "АЗС",
            ],
        }
    )


def test_get_profitable_categories(operations: pd.DataFrame) -> None:
    """Тест корректности расчета кешбэка и формирования JSON."""

    result = get_profitable_categories(operations, 2026, 12)

    parsed_result = json.loads(result)

    assert parsed_result == {
        "Супермаркеты": 500,
        "Рестораны": 250,
        "АЗС": 50,
    }


def test_get_profitable_categories_sorting(operations: pd.DataFrame) -> None:
    """Тест сортировки категорий по размеру кешбэка."""

    result = get_profitable_categories(operations, 2026, 12)

    parsed_result = json.loads(result)

    cashback_values = list(parsed_result.values())

    assert cashback_values == sorted(cashback_values, reverse=True)


def test_get_profitable_categories_returns_all_categories(
    operations: pd.DataFrame,
) -> None:
    """Тест возврата всех категорий, а не только трех."""

    data = operations.copy()

    new_operation = pd.DataFrame(
        {
            "Дата операции": ["25.12.2026 12:00:00"],
            "Дата платежа": ["25.12.2026"],
            "Статус": ["OK"],
            "Сумма платежа": [-500],
            "Категория": ["Книги"],
        }
    )

    data = pd.concat([data, new_operation], ignore_index=True)

    result = get_profitable_categories(data, 2026, 12)

    parsed_result = json.loads(result)

    assert len(parsed_result) == 4
    assert "Книги" in parsed_result


def test_get_profitable_categories_without_expenses(
    operations: pd.DataFrame,
) -> None:
    """Тест неучета пополнений и других доходных операций."""

    result = get_profitable_categories(operations, 2026, 12)

    parsed_result = json.loads(result)

    assert "Пополнение" not in parsed_result


def test_get_profitable_categories_filter_by_month(
    operations: pd.DataFrame,
) -> None:
    """Тест фильтрации операций по выбранному месяцу."""

    result = get_profitable_categories(operations, 2026, 11)

    parsed_result = json.loads(result)

    assert parsed_result == {
        "Транспорт": 150,
    }


def test_get_profitable_categories_ignore_failed_ones(
    operations: pd.DataFrame,
) -> None:
    """Тест неучета неуспешных операций."""

    result = get_profitable_categories(operations, 2026, 12)

    parsed_result = json.loads(result)

    assert "Супермаркеты" in parsed_result
    assert parsed_result["Супермаркеты"] == 500


def test_get_profitable_categories_ignore_empty_categories(
    operations: pd.DataFrame,
) -> None:
    """Тест неучета операций без категории."""

    result = get_profitable_categories(operations, 2026, 12)

    parsed_result = json.loads(result)

    assert None not in parsed_result
    assert "null" not in parsed_result


def test_get_profitable_categories_missing_columns() -> None:
    """Тест обработки таблицы с отсутствующими столбцами."""

    data = pd.DataFrame(
        {
            "Дата операции": ["15.12.2026 10:30:00"],
            "Статус": ["OK"],
            "Сумма платежа": [-10000],
        }
    )

    with pytest.raises(
        ValueError,
        match="В таблице отсутствуют необходимые данные.",
    ):
        get_profitable_categories(data, 2026, 12)


def test_simple_search() -> None:
    """Тест поиска операций по описанию и категории."""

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

    parsed_result = json.loads(result)

    assert len(parsed_result) == 3
    assert parsed_result[0]["Описание"] == "Покупка кофе"
    assert parsed_result[1]["Категория"] == "Кофе"
    assert parsed_result[2]["Описание"] == "Кофе в кафе"


def test_simple_search_missing_columns() -> None:
    """Тест поиска при отсутствии необходимых столбцов."""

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
