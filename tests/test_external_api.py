from unittest.mock import MagicMock, patch

import pytest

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
