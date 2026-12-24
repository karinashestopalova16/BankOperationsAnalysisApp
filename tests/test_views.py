from typing import cast
from unittest.mock import MagicMock, mock_open, patch

import pandas as pd
import pytest

from src.views import (
    filter_operations_by_date,
    get_cards_summary,
    get_currency_rates,
    get_greeting,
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
    """Тест функции проверки получения пять самых крупных транзакций"""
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
    assert [item["amount"] for item in result] == [-900, -700, -500, -300, -200]
    assert result[0] == {
        "date": "04.12.2026",
        "amount": -900,
        "category": "Покупки",
        "description": "Покупка 4",
    }


def test_filter_operations_by_date() -> None:
    """Тест функции, которая фильрует операции с начала месяца по текущую дату"""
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


@patch("src.views.requests.get")
@patch("builtins.open", new_callable=mock_open, read_data='{"user_currencies": ["USD", "EUR"]}')
@patch("src.views.load_dotenv")
def test_get_currency_rates(
    mock_load_dotenv: MagicMock,
    mock_file: MagicMock,
    mock_get: MagicMock,
) -> None:
    """Тест функции, выводящей актуальные курсы валют относительно рубля"""

    mock_get.return_value.json.return_value = {
        "base": "EUR",
        "rates": {
            "USD": 1.066838,
            "RUB": 88.227071,
        },
    }

    mock_get.return_value.raise_for_status.return_value = None

    result = get_currency_rates()

    expected = [
        {"currency": "USD", "rate": 82.7},
        {"currency": "EUR", "rate": 88.23},
    ]

    assert result == expected


@patch("src.views.requests.get")
@patch("builtins.open", new_callable=mock_open, read_data='{"user_currencies": ["USD", "RUB"]}')
@patch("src.views.load_dotenv")
def test_get_currency_rates_with_rub(
    mock_load_dotenv: MagicMock,
    mock_file: MagicMock,
    mock_get: MagicMock,
) -> None:
    """
    Тест функции, выводящей актуальные курсы валют относительно рубля,
    при наличии RUB в пользовательских настройках
    """

    mock_get.return_value.json.return_value = {
        "base": "EUR",
        "rates": {
            "USD": 1.066838,
            "RUB": 88.227071,
        },
    }

    mock_get.return_value.raise_for_status.return_value = None

    result = get_currency_rates()

    expected = [
        {"currency": "USD", "rate": 82.7},
        {"currency": "RUB", "rate": 1.0},
    ]

    assert result == expected


@patch("src.views.requests.get")
@patch("builtins.open", new_callable=mock_open, read_data='{"user_currencies": ["USD", "EUR"]}')
@patch("src.views.load_dotenv")
def test_get_currency_rates_with_rub_base(
    mock_load_dotenv: MagicMock,
    mock_file: MagicMock,
    mock_get: MagicMock,
) -> None:
    """
    Тест функции, выводящей актуальные курсы валют относительно рубля,
    если RUB - базовая валюта
    """

    mock_get.return_value.json.return_value = {
        "base": "RUB",
        "rates": {
            "USD": 0.012,
            "EUR": 0.011,
        },
    }

    mock_get.return_value.raise_for_status.return_value = None

    result = get_currency_rates()

    expected = [
        {"currency": "USD", "rate": 83.33},
        {"currency": "EUR", "rate": 90.91},
    ]

    assert result == expected


@patch("src.views.requests.get")
@patch("builtins.open", new_callable=mock_open)
@patch("src.views.os.getenv")
@patch("src.views.load_dotenv")
def test_get_stock_prices(
    mock_load_dotenv: MagicMock,
    mock_getenv: MagicMock,
    mock_file: MagicMock,
    mock_get: MagicMock,
) -> None:
    """Тест проверки возврата трех акций с правильными ценами, API получает 1 запрос"""
    mock_getenv.return_value = "test_api_key"
    mock_file.return_value.read.return_value = '{"user_stocks": ["AAPL", "AMZN", "GOOGL"]}'

    mock_response = MagicMock()
    mock_response.json.return_value = {
        "data": [
            {"symbol": "GOOGL", "close": 289.92},
            {"symbol": "AAPL", "close": 341.54},
            {"symbol": "AMZN", "close": 272.83},
        ]
    }
    mock_get.return_value = mock_response

    result = get_stock_prices()

    assert result == [
        {"stock": "AAPL", "price": 341.54},
        {"stock": "AMZN", "price": 272.83},
        {"stock": "GOOGL", "price": 289.92},
    ]
    mock_get.assert_called_once()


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

    top_transactions = cast(list[dict[str, str | float]], result["top_transactions"])

    assert [item["amount"] for item in top_transactions] == [-900, -500]

    assert result["currency_rates"] == [
        {"currency": "USD", "rate": 80.5},
    ]

    assert result["stock_prices"] == [
        {"stock": "AAPL", "price": 250.0},
    ]

    assert set(result.keys()) == {
        "greeting",
        "cards",
        "top_transactions",
        "currency_rates",
        "stock_prices",
    }

    mock_currency_rates.assert_called_once()
    mock_stock_prices.assert_called_once()
