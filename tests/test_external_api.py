from typing import Any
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


@patch("src.external_api.requests.get")
@patch("src.external_api.load_dotenv")
@patch("src.external_api.os.getenv")
def test_fetch_currency_rates_invalid_json(
    mock_getenv: MagicMock,
    mock_load_dotenv: MagicMock,
    mock_get: MagicMock,
) -> None:
    """Тест обработки некорректного JSON от API курсов валют"""

    mock_getenv.return_value = "test_api_key"

    mock_response = MagicMock()
    mock_response.json.side_effect = ValueError("Invalid JSON")
    mock_get.return_value = mock_response

    with pytest.raises(
        ValueError,
        match="API курсов валют вернул некорректный JSON.",
    ):
        fetch_currency_rates(["USD", "EUR"])


@pytest.mark.parametrize(
    "rate",
    [0, -1, "invalid", True],
)
@patch("src.external_api.requests.get")
@patch("src.external_api.load_dotenv")
@patch("src.external_api.os.getenv")
def test_fetch_currency_rates_invalid_rate(
    mock_getenv: MagicMock,
    mock_load_dotenv: MagicMock,
    mock_get: MagicMock,
    rate: int | str | bool,
) -> None:
    """Тест обработки некорректного курса валют"""

    mock_getenv.return_value = "test_api_key"

    mock_response = MagicMock()
    mock_response.json.return_value = {
        "base": "EUR",
        "rates": {
            "USD": rate,
            "RUB": 88.227071,
        },
    }
    mock_get.return_value = mock_response

    with pytest.raises(
        ValueError,
        match="Некорректный курс валюты USD.",
    ):
        fetch_currency_rates(["USD", "EUR"])


@pytest.mark.parametrize(
    "response_data",
    [
        {"rates": {"USD": 1.06, "RUB": 88.22}},
        {"base": "EUR"},
    ],
)
@patch("src.external_api.requests.get")
@patch("src.external_api.load_dotenv")
@patch("src.external_api.os.getenv")
def test_fetch_currency_rates_missing_required_data(
    mock_getenv: MagicMock,
    mock_load_dotenv: MagicMock,
    mock_get: MagicMock,
    response_data: dict[str, Any],
) -> None:
    """Тест обработки отсутствующих обязательных данных в ответе API"""

    mock_getenv.return_value = "test_api_key"

    mock_response = MagicMock()
    mock_response.json.return_value = response_data
    mock_get.return_value = mock_response

    with pytest.raises(
        ValueError,
        match="В ответе API курсов валют отсутствуют необходимые данные.",
    ):
        fetch_currency_rates(["USD", "EUR"])


@patch("src.external_api.requests.get")
@patch("src.external_api.load_dotenv")
@patch("src.external_api.os.getenv")
def test_fetch_currency_rates_invalid_rates_type(
    mock_getenv: MagicMock,
    mock_load_dotenv: MagicMock,
    mock_get: MagicMock,
) -> None:
    """Тест обработки некорректного типа курсов валют"""

    mock_getenv.return_value = "test_api_key"

    mock_response = MagicMock()
    mock_response.json.return_value = {
        "base": "EUR",
        "rates": ["USD", "RUB"],
    }
    mock_get.return_value = mock_response

    with pytest.raises(
        ValueError,
        match="Некорректный формат курсов валют.",
    ):
        fetch_currency_rates(["USD", "EUR"])


@patch("src.external_api.requests.get")
@patch("src.external_api.load_dotenv")
@patch("src.external_api.os.getenv")
def test_fetch_currency_rates_invalid_base_type(
    mock_getenv: MagicMock,
    mock_load_dotenv: MagicMock,
    mock_get: MagicMock,
) -> None:
    """Тест обработки некорректного типа базовой валюты"""

    mock_getenv.return_value = "test_api_key"

    mock_response = MagicMock()
    mock_response.json.return_value = {
        "base": 123,
        "rates": {
            "USD": 1.066838,
            "RUB": 88.227071,
        },
    }
    mock_get.return_value = mock_response

    with pytest.raises(
        ValueError,
        match="Некорректная базовая валюта в ответе API.",
    ):
        fetch_currency_rates(["USD", "EUR"])


@pytest.mark.parametrize(
    "response_data",
    [
        ["invalid", "response"],
        {"data": "invalid"},
        {},
    ],
)
@patch("src.external_api.requests.get")
@patch("src.external_api.load_dotenv")
@patch("src.external_api.os.getenv")
def test_fetch_stock_prices_invalid_response(
    mock_getenv: MagicMock,
    mock_load_dotenv: MagicMock,
    mock_get: MagicMock,
    response_data: dict[str, Any] | list[Any],
) -> None:
    """Тест обработки некорректного ответа API цен акций"""

    mock_getenv.return_value = "test_api_key"

    mock_response = MagicMock()
    mock_response.json.return_value = response_data
    mock_get.return_value = mock_response

    with pytest.raises(
        ValueError,
        match="Некорректный формат ответа API цен акций.",
    ):
        fetch_stock_prices(["AAPL"])


@patch("src.external_api.requests.get")
@patch("src.external_api.load_dotenv")
@patch("src.external_api.os.getenv")
def test_fetch_stock_prices_invalid_item(
    mock_getenv: MagicMock,
    mock_load_dotenv: MagicMock,
    mock_get: MagicMock,
) -> None:
    """Тест обработки некорректной записи акции"""

    mock_getenv.return_value = "test_api_key"

    mock_response = MagicMock()
    mock_response.json.return_value = {
        "data": ["invalid item"],
    }
    mock_get.return_value = mock_response

    with pytest.raises(
        ValueError,
        match="Некорректная запись в ответе API цен акций.",
    ):
        fetch_stock_prices(["AAPL"])


@pytest.mark.parametrize(
    "item",
    [
        {"close": 250.0},
        {"symbol": "AAPL"},
        {"symbol": "AAPL", "close": "invalid"},
    ],
)
@patch("src.external_api.requests.get")
@patch("src.external_api.load_dotenv")
@patch("src.external_api.os.getenv")
def test_fetch_stock_prices_invalid_item_data(
    mock_getenv: MagicMock,
    mock_load_dotenv: MagicMock,
    mock_get: MagicMock,
    item: dict[str, Any],
) -> None:
    """Тест обработки некорректных данных акции"""

    mock_getenv.return_value = "test_api_key"

    mock_response = MagicMock()
    mock_response.json.return_value = {
        "data": [item],
    }
    mock_get.return_value = mock_response

    with pytest.raises(
        ValueError,
        match="В ответе API отсутствует корректная цена акции.",
    ):
        fetch_stock_prices(["AAPL"])


@pytest.mark.parametrize(
    "price",
    [0, -1, True],
)
@patch("src.external_api.requests.get")
@patch("src.external_api.load_dotenv")
@patch("src.external_api.os.getenv")
def test_fetch_stock_prices_invalid_price(
    mock_getenv: MagicMock,
    mock_load_dotenv: MagicMock,
    mock_get: MagicMock,
    price: int | bool,
) -> None:
    """Тест обработки нулевой, отрицательной и булевой цены акции"""

    mock_getenv.return_value = "test_api_key"

    mock_response = MagicMock()
    mock_response.json.return_value = {
        "data": [
            {"symbol": "AAPL", "close": price},
        ],
    }
    mock_get.return_value = mock_response

    with pytest.raises(
        ValueError,
        match="Некорректная цена акции AAPL.",
    ):
        fetch_stock_prices(["AAPL"])


@patch("src.external_api.requests.get")
@patch("src.external_api.load_dotenv")
@patch("src.external_api.os.getenv")
def test_fetch_stock_prices_invalid_json(
    mock_getenv: MagicMock,
    mock_load_dotenv: MagicMock,
    mock_get: MagicMock,
) -> None:
    """Тест обработки некорректного JSON от API цен акций"""

    mock_getenv.return_value = "test_api_key"

    mock_response = MagicMock()
    mock_response.json.side_effect = ValueError("Invalid JSON")
    mock_get.return_value = mock_response

    with pytest.raises(
        ValueError,
        match="API цен акций вернул некорректный JSON.",
    ):
        fetch_stock_prices(["AAPL"])
