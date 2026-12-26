from typing import cast
from unittest.mock import MagicMock, mock_open, patch

import pandas as pd
import pytest

from src.views import (
    filter_operations_by_date,
    get_cards_summary,
    get_currency_rates,
    get_expenses,
    get_greeting,
    get_incomes,
    get_main_page,
    get_stock_prices,
    get_top_transactions,
)


@pytest.mark.parametrize(
    "time, expected",
    [
        ("2021-12-31 06:00:00", "Доброе утро"),
        ("2021-12-31 11:59:59", "Доброе утро"),
        ("2021-12-31 12:00:00", "Добрый день"),
        ("2021-12-31 17:59:59", "Добрый день"),
        ("2021-12-31 18:00:00", "Добрый вечер"),
        ("2021-12-31 22:59:59", "Добрый вечер"),
        ("2021-12-31 23:00:00", "Доброй ночи"),
        ("2021-12-31 05:59:59", "Доброй ночи"),
    ],
)
def test_get_greeting(time: str, expected: str) -> None:
    """Тест функции вывода приветствия, основанного на времени"""
    assert get_greeting(time) == expected


def test_get_top_transactions() -> None:
    """Тест функции проверки получения пяти самых крупных транзакций"""
    operations = pd.DataFrame(
        {
            "Дата операции": [
                "01.12.2026 10:00:00",
                "02.12.2026 11:00:00",
                "03.12.2026 12:00:00",
                "04.12.2026 13:00:00",
                "05.12.2026 14:00:00",
                "06.12.2026 15:00:00",
            ],
            "Сумма платежа": [-100, -500, -200, -900, -300, -700],
            "Категория": [
                "Продукты",
                "Транспорт",
                "Кафе",
                "Покупки",
                "Аптеки",
                "Развлечения",
            ],
            "Описание": [
                "Покупка 1",
                "Покупка 2",
                "Покупка 3",
                "Покупка 4",
                "Покупка 5",
                "Покупка 6",
            ],
        }
    )

    result = get_top_transactions(operations)

    assert len(result) == 5
    assert [item["amount"] for item in result] == [
        -900,
        -700,
        -500,
        -300,
        -200,
    ]
    assert result[0] == {
        "date": "04.12.2026",
        "amount": -900,
        "category": "Покупки",
        "description": "Покупка 4",
    }


def test_filter_operations_by_date() -> None:
    """Тест функции, которая фильтрует операции с начала месяца по текущую дату"""
    operations = pd.DataFrame(
        {
            "Дата операции": [
                "30.11.2026 10:00:00",
                "01.12.2026 09:00:00",
                "15.12.2026 12:00:00",
                "22.12.2026 18:00:00",
                "23.12.2026 10:00:00",
            ],
            "Сумма платежа": [100, 200, 300, 400, 500],
        }
    )

    result = filter_operations_by_date(operations, "2026-12-22 23:59:59")

    assert len(result) == 3
    assert result["Сумма платежа"].tolist() == [200, 300, 400]


def test_get_cards_summary() -> None:
    """Тест функции, которая выводит сводку о расходах и кешбэке"""
    operations = pd.DataFrame(
        {
            "Номер карты": [
                "*1234",
                "*1234",
                "*5678",
                "*1234",
                "*5678",
                None,
            ],
            "Статус": [
                "OK",
                "OK",
                "OK",
                "FAILED",
                "OK",
                "OK",
            ],
            "Сумма платежа": [
                -150.50,
                -49.50,
                -100.00,
                -500.00,
                50.00,
                -75.00,
            ],
        }
    )

    result = get_cards_summary(operations)

    expected = [
        {
            "last_digits": "1234",
            "total_spent": 200.0,
            "cashback": 2.0,
        },
        {
            "last_digits": "5678",
            "total_spent": 100.0,
            "cashback": 1.0,
        },
    ]

    assert result == expected


def test_get_expenses() -> None:
    """Тест функции, которая возвращает расходы по категориям"""

    operations = pd.DataFrame(
        {
            "Статус": [
                "OK",
                "OK",
                "OK",
                "OK",
                "OK",
                "OK",
                "OK",
                "OK",
                "OK",
                "OK",
                "OK",
                "OK",
                "FAILED",
                "OK",
            ],
            "Сумма платежа": [
                -900,
                -800,
                -700,
                -600,
                -500,
                -400,
                -300,
                -200,
                -100,
                -150,
                -250,
                500,
                -10000,
                -300,
            ],
            "Категория": [
                "Супермаркеты",
                "Фастфуд",
                "Транспорт",
                "Ж/д билеты",
                "Различные товары",
                "Связь",
                "Аптеки",
                "Цветы",
                "Книги",
                "Переводы",
                "Наличные",
                "Переводы",
                "Переводы",
                "Наличные",
            ],
        }
    )

    result = get_expenses(operations)

    assert result == {
        "Супермаркеты": 900,
        "Фастфуд": 800,
        "Транспорт": 700,
        "Ж/д билеты": 600,
        "Различные товары": 500,
        "Связь": 400,
        "Аптеки": 300,
        "Остальное": 300,
        "Переводы": 150,
        "Наличные": 550,
    }


def test_get_incomes() -> None:
    """Тест функции, которая возвращает доходы по категориям"""
    operations = pd.DataFrame(
        {
            "Статус": ["OK", "OK", "OK", "FAILED", "OK"],
            "Сумма платежа": [1000.50, 500.40, -200.00, 3000.00, 250.60],
            "Категория": [
                "Зарплата",
                "Зарплата",
                "Покупки",
                "Зарплата",
                "Возврат",
            ],
        }
    )

    result = get_incomes(operations)

    assert result == {
        "Зарплата": 1501,
        "Возврат": 251,
    }


@patch(
    "builtins.open",
    new_callable=mock_open,
    read_data='{"user_currencies": ["USD", "EUR"]}',
)
@patch("src.views.fetch_currency_rates")
def test_get_currency_rates(
    mock_fetch: MagicMock,
    mock_file: MagicMock,
) -> None:
    """Тест функции, выводящей актуальные курсы валют относительно рубля"""
    mock_fetch.return_value = {
        "base": "EUR",
        "rates": {
            "USD": 1.066838,
            "RUB": 88.227071,
        },
    }

    result = get_currency_rates()

    expected = [
        {"currency": "USD", "rate": 82.7},
        {"currency": "EUR", "rate": 88.23},
    ]

    assert result == expected
    mock_fetch.assert_called_once_with(["USD", "EUR"])


@patch(
    "builtins.open",
    new_callable=mock_open,
    read_data='{"user_currencies": ["USD", "RUB"]}',
)
@patch("src.views.fetch_currency_rates")
def test_get_currency_rates_with_rub(
    mock_fetch: MagicMock,
    mock_file: MagicMock,
) -> None:
    """Тест функции, выводящей актуальные курсы валют относительно рубля"""
    mock_fetch.return_value = {
        "base": "EUR",
        "rates": {
            "USD": 1.066838,
            "RUB": 88.227071,
        },
    }

    result = get_currency_rates()

    expected = [
        {"currency": "USD", "rate": 82.7},
        {"currency": "RUB", "rate": 1.0},
    ]

    assert result == expected
    mock_fetch.assert_called_once_with(["USD", "RUB"])


@patch(
    "builtins.open",
    new_callable=mock_open,
    read_data='{"user_currencies": ["USD", "EUR"]}',
)
@patch("src.views.fetch_currency_rates")
def test_get_currency_rates_with_rub_base(
    mock_fetch: MagicMock,
    mock_file: MagicMock,
) -> None:
    """Тест функции, выводящей актуальные курсы валют относительно рубля"""
    mock_fetch.return_value = {
        "base": "RUB",
        "rates": {
            "USD": 0.012,
            "EUR": 0.011,
        },
    }

    result = get_currency_rates()

    expected = [
        {"currency": "USD", "rate": 83.33},
        {"currency": "EUR", "rate": 90.91},
    ]

    assert result == expected
    mock_fetch.assert_called_once_with(["USD", "EUR"])


@patch(
    "builtins.open",
    new_callable=mock_open,
    read_data='{"user_stocks": ["AAPL", "AMZN", "GOOGL"]}',
)
@patch("src.views.fetch_stock_prices")
def test_get_stock_prices(
    mock_fetch: MagicMock,
    mock_file: MagicMock,
) -> None:
    """Тест проверки возврата трех акций с правильными ценами"""
    mock_fetch.return_value = {
        "GOOGL": 289.92,
        "AAPL": 341.54,
        "AMZN": 272.83,
    }

    result = get_stock_prices()

    assert result == [
        {"stock": "AAPL", "price": 341.54},
        {"stock": "AMZN", "price": 272.83},
        {"stock": "GOOGL", "price": 289.92},
    ]

    mock_fetch.assert_called_once_with(["AAPL", "AMZN", "GOOGL"])


@patch("src.views.get_stock_prices")
@patch("src.views.get_currency_rates")
def test_get_main_page(
    mock_currency_rates: MagicMock,
    mock_stock_prices: MagicMock,
) -> None:
    """Тест функции, формирующей данные для главной страницы"""

    operations = pd.DataFrame(
        {
            "Дата операции": [
                "30.11.2026 10:00:00",
                "01.12.2026 11:00:00",
                "02.12.2026 12:00:00",
                "03.12.2026 13:00:00",
                "04.12.2026 14:00:00",
            ],
            "Дата платежа": [
                "30.11.2026",
                "01.12.2026",
                "02.12.2026",
                "03.12.2026",
                "04.12.2026",
            ],
            "Номер карты": [
                "*1234",
                "*1234",
                "*5678",
                "*1234",
                "*1234",
            ],
            "Статус": ["OK", "OK", "OK", "OK", "OK"],
            "Сумма платежа": [-100, -500, -900, 2000, -700],
            "Категория": [
                "Продукты",
                "Транспорт",
                "Покупки",
                "Пополнение",
                "Кафе",
            ],
            "Описание": [
                "Покупка 1",
                "Покупка 2",
                "Покупка 3",
                "Пополнение карты",
                "Покупка 5",
            ],
        }
    )

    mock_currency_rates.return_value = [
        {"currency": "USD", "rate": 80.5},
    ]

    mock_stock_prices.return_value = [
        {"stock": "AAPL", "price": 250.0},
    ]

    result = get_main_page(
        "2026-12-03 23:59:59",
        operations,
    )

    assert result["greeting"] == "Доброй ночи"

    assert result["cards"] == [
        {
            "last_digits": "1234",
            "total_spent": 500.0,
            "cashback": 5.0,
        },
        {
            "last_digits": "5678",
            "total_spent": 900.0,
            "cashback": 9.0,
        },
    ]

    top_transactions = cast(
        list[dict[str, str | float]],
        result["top_transactions"],
    )

    assert [item["amount"] for item in top_transactions] == [-900, -500]

    assert result["expenses"] == {
        "Транспорт": 500,
        "Покупки": 900,
        "Остальное": 0,
        "Переводы": 0,
        "Наличные": 0,
    }

    assert result["incomes"] == {
        "Пополнение": 2000,
    }

    assert result["currency_rates"] == [
        {"currency": "USD", "rate": 80.5},
    ]

    assert result["stock_prices"] == [
        {"stock": "AAPL", "price": 250.0},
    ]

    assert result["api_errors"] == {}

    assert set(result.keys()) == {
        "greeting",
        "cards",
        "top_transactions",
        "expenses",
        "incomes",
        "currency_rates",
        "stock_prices",
        "api_errors",
    }

    mock_currency_rates.assert_called_once()
    mock_stock_prices.assert_called_once()


@patch("src.views.get_stock_prices")
@patch("src.views.get_currency_rates")
def test_get_main_page_currency_api_error(
    mock_currency_rates: MagicMock,
    mock_stock_prices: MagicMock,
) -> None:
    """Тест обработки ошибки API курсов валют"""

    mock_currency_rates.side_effect = RuntimeError("Не удалось получить курсы валют от API.")
    mock_stock_prices.return_value = [
        {"stock": "AAPL", "price": 250.0},
    ]

    operations = pd.DataFrame(
        {
            "Дата операции": ["01.12.2026 10:00:00"],
            "Дата платежа": ["01.12.2026"],
            "Номер карты": ["*1234"],
            "Статус": ["OK"],
            "Сумма платежа": [-100],
            "Категория": ["Продукты"],
            "Описание": ["Покупка"],
        }
    )

    result = get_main_page("2026-12-01 23:59:59", operations)

    assert result["currency_rates"] == []
    assert result["stock_prices"] == [
        {"stock": "AAPL", "price": 250.0},
    ]
    assert result["api_errors"] == {
        "currency_rates": "Не удалось получить курсы валют от API.",
    }

    mock_currency_rates.assert_called_once()
    mock_stock_prices.assert_called_once()


@patch("src.views.get_stock_prices")
@patch("src.views.get_currency_rates")
def test_get_main_page_stock_api_error(
    mock_currency_rates: MagicMock,
    mock_stock_prices: MagicMock,
) -> None:
    """Тест обработки ошибки API цен акций"""

    mock_currency_rates.return_value = [
        {"currency": "USD", "rate": 80.5},
    ]
    mock_stock_prices.side_effect = RuntimeError("Не удалось получить цены акций от API.")

    operations = pd.DataFrame(
        {
            "Дата операции": ["01.12.2026 10:00:00"],
            "Дата платежа": ["01.12.2026"],
            "Номер карты": ["*1234"],
            "Статус": ["OK"],
            "Сумма платежа": [-100],
            "Категория": ["Продукты"],
            "Описание": ["Покупка"],
        }
    )

    result = get_main_page("2026-12-01 23:59:59", operations)

    assert result["currency_rates"] == [
        {"currency": "USD", "rate": 80.5},
    ]
    assert result["stock_prices"] == []
    assert result["api_errors"] == {
        "stock_prices": "Не удалось получить цены акций от API.",
    }

    mock_currency_rates.assert_called_once()
    mock_stock_prices.assert_called_once()
