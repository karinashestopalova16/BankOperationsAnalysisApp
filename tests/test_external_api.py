from unittest.mock import MagicMock, patch

import pytest
import requests

from src.external_api import fetch_currency_rates, fetch_stock_prices


@patch("src.external_api.requests.get")
@patch("src.external_api.load_dotenv")
@patch("src.external_api.os.getenv")
def test_fetch_currency_rates(
    mock_getenv: MagicMock,
    mock_load_dotenv: MagicMock,
    mock_get: MagicMock,
) -> None:
    """Тест получения курсов валют от внешнего API"""

    mock_getenv.return_value = "test_api_key"

    mock_response = MagicMock()
    mock_response.json.return_value = {
        "base": "EUR",
        "rates": {
            "USD": 1.066838,
            "RUB": 88.227071,
        },
    }
    mock_get.return_value = mock_response

    result = fetch_currency_rates(["USD", "EUR"])

    assert result == {
        "base": "EUR",
        "rates": {
            "USD": 1.066838,
            "RUB": 88.227071,
        },
    }

    mock_load_dotenv.assert_called_once()
    mock_getenv.assert_called_once_with("APILAYER_API_KEY")

    mock_get.assert_called_once_with(
        "https://api.apilayer.net/exchangerate/latest",
        params={
            "access_key": "test_api_key",
            "symbols": "USD,EUR,RUB",
        },
        timeout=10,
    )

    mock_response.raise_for_status.assert_called_once()


@patch("src.external_api.requests.get")
@patch("src.external_api.load_dotenv")
@patch("src.external_api.os.getenv")
def test_fetch_stock_prices(
    mock_getenv: MagicMock,
    mock_load_dotenv: MagicMock,
    mock_get: MagicMock,
) -> None:
    """Тест получения цен акций от внешнего API"""

    mock_getenv.return_value = "test_api_key"

    mock_response = MagicMock()
    mock_response.json.return_value = {
        "data": [
            {"symbol": "GOOGL", "close": 289.92},
            {"symbol": "AAPL", "close": 341.54},
            {"symbol": "AMZN", "close": 272.83},
        ]
    }
    mock_get.return_value = mock_response

    result = fetch_stock_prices(["AAPL", "AMZN", "GOOGL"])

    assert result == {
        "GOOGL": 289.92,
        "AAPL": 341.54,
        "AMZN": 272.83,
    }

    mock_load_dotenv.assert_called_once()
    mock_getenv.assert_called_once_with("APILAYER_API_KEY")

    mock_get.assert_called_once_with(
        "https://api.apilayer.net/marketstack/v2/eod/latest",
        params={
            "access_key": "test_api_key",
            "symbols": "AAPL,AMZN,GOOGL",
        },
        timeout=10,
    )

    mock_response.raise_for_status.assert_called_once()


@patch("src.external_api.requests.get")
@patch("src.external_api.load_dotenv")
@patch("src.external_api.os.getenv")
def test_fetch_currency_rates_invalid_response(
    mock_getenv: MagicMock,
    mock_load_dotenv: MagicMock,
    mock_get: MagicMock,
) -> None:
    """Тест обработки некорректного ответа API курсов валют"""

    mock_getenv.return_value = "test_api_key"

    mock_response = MagicMock()
    mock_response.json.return_value = ["invalid", "response"]
    mock_get.return_value = mock_response

    with pytest.raises(
        ValueError,
        match="Некорректный формат ответа API курсов валют.",
    ):
        fetch_currency_rates(["USD", "EUR"])

    mock_response.raise_for_status.assert_called_once()


@patch("src.external_api.requests.get")
@patch("src.external_api.load_dotenv")
@patch("src.external_api.os.getenv")
def test_fetch_currency_rates_without_api_key(
    mock_getenv: MagicMock,
    mock_load_dotenv: MagicMock,
    mock_get: MagicMock,
) -> None:
    """Тест обработки отсутствующего API-ключа"""

    mock_getenv.return_value = None

    with pytest.raises(
        ValueError,
        match="Не задан API-ключ APILayer.",
    ):
        fetch_currency_rates(["USD", "EUR"])

    mock_load_dotenv.assert_called_once()
    mock_get.assert_not_called()


@patch("src.external_api.requests.get")
@patch("src.external_api.load_dotenv")
@patch("src.external_api.os.getenv")
def test_fetch_currency_rates_connection_error(
    mock_getenv: MagicMock,
    mock_load_dotenv: MagicMock,
    mock_get: MagicMock,
) -> None:
    """Тест обработки сетевой ошибки при получении курсов валют"""

    mock_getenv.return_value = "test_api_key"
    mock_get.side_effect = requests.ConnectionError("Connection failed")

    with pytest.raises(
        RuntimeError,
        match="Не удалось получить курсы валют от API.",
    ):
        fetch_currency_rates(["USD", "EUR"])

    mock_get.assert_called_once()


@patch("src.external_api.requests.get")
@patch("src.external_api.load_dotenv")
@patch("src.external_api.os.getenv")
def test_fetch_stock_prices_connection_error(
    mock_getenv: MagicMock,
    mock_load_dotenv: MagicMock,
    mock_get: MagicMock,
) -> None:
    """Тест обработки сетевой ошибки при получении цен акций"""

    mock_getenv.return_value = "test_api_key"
    mock_get.side_effect = requests.ConnectionError("Connection failed")

    with pytest.raises(
        RuntimeError,
        match="Не удалось получить цены акций от API.",
    ):
        fetch_stock_prices(["AAPL", "AMZN"])

    mock_get.assert_called_once()


@patch("src.external_api.requests.get")
@patch("src.external_api.load_dotenv")
@patch("src.external_api.os.getenv")
def test_fetch_currency_rates_missing_currency(
    mock_getenv: MagicMock,
    mock_load_dotenv: MagicMock,
    mock_get: MagicMock,
) -> None:
    """Тест обработки отсутствующей валюты в ответе API"""

    mock_getenv.return_value = "test_api_key"

    mock_response = MagicMock()
    mock_response.json.return_value = {
        "base": "EUR",
        "rates": {
            "RUB": 88.227071,
        },
    }
    mock_get.return_value = mock_response

    with pytest.raises(
        ValueError,
        match="API не вернул курсы валют: USD.",
    ):
        fetch_currency_rates(["USD", "EUR"])


@patch("src.external_api.requests.get")
@patch("src.external_api.load_dotenv")
@patch("src.external_api.os.getenv")
def test_fetch_stock_prices_missing_stock(
    mock_getenv: MagicMock,
    mock_load_dotenv: MagicMock,
    mock_get: MagicMock,
) -> None:
    """Тест обработки отсутствующей акции в ответе API"""

    mock_getenv.return_value = "test_api_key"

    mock_response = MagicMock()
    mock_response.json.return_value = {
        "data": [
            {"symbol": "AAPL", "close": 341.54},
        ]
    }
    mock_get.return_value = mock_response

    with pytest.raises(
        ValueError,
        match="API не вернул цены акций: AMZN.",
    ):
        fetch_stock_prices(["AAPL", "AMZN"])
