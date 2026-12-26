import os
from typing import Any

import requests
from dotenv import load_dotenv


def get_api_key() -> str:
    """Функция, которая возвращает API-ключ APILayer"""

    load_dotenv()
    api_key = os.getenv("APILAYER_API_KEY")

    if not api_key:
        raise ValueError("Не задан API-ключ APILayer.")

    return api_key


def fetch_currency_rates(currencies: list[str]) -> dict[str, Any]:
    """Функция, которая получает данные о курсах валют с внешнего API"""

    api_key = get_api_key()

    url = "https://api.apilayer.net/exchangerate/latest"
    params = {
        "access_key": api_key,
        "symbols": ",".join(dict.fromkeys(currencies + ["RUB"])),
    }

    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
    except requests.RequestException as error:
        raise RuntimeError("Не удалось получить курсы валют от API.") from error
    except ValueError as error:
        raise ValueError("API курсов валют вернул некорректный JSON.") from error

    if not isinstance(data, dict):
        raise ValueError("Некорректный формат ответа API курсов валют.")

    if "base" not in data or "rates" not in data:
        raise ValueError("В ответе API курсов валют отсутствуют необходимые данные.")

    rates = data["rates"]

    if not isinstance(rates, dict):
        raise ValueError("Некорректный формат курсов валют.")

    base_currency = data["base"]

    if not isinstance(base_currency, str):
        raise ValueError("Некорректная базовая валюта в ответе API.")

    required_currencies = set(currencies + ["RUB"]) - {base_currency}
    missing_currencies = required_currencies - rates.keys()

    if missing_currencies:
        raise ValueError(f"API не вернул курсы валют: {', '.join(sorted(missing_currencies))}.")

    for currency in required_currencies:
        rate = rates[currency]

        if not isinstance(rate, (int, float)) or isinstance(rate, bool) or rate <= 0:
            raise ValueError(f"Некорректный курс валюты {currency}.")

    return data


def fetch_stock_prices(stocks: list[str]) -> dict[str, Any]:
    """Функция, которая получает доступные цены акций с внешнего API"""

    api_key = get_api_key()

    url = "https://api.apilayer.net/marketstack/v2/eod/latest"
    params = {
        "access_key": api_key,
        "symbols": ",".join(stocks),
    }

    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
    except requests.RequestException as error:
        raise RuntimeError("Не удалось получить цены акций от API.") from error
    except ValueError as error:
        raise ValueError("API цен акций вернул некорректный JSON.") from error

    if not isinstance(data, dict) or not isinstance(data.get("data"), list):
        raise ValueError("Некорректный формат ответа API цен акций.")

    result = {}

    for item in data["data"]:
        if not isinstance(item, dict):
            raise ValueError("Некорректная запись в ответе API цен акций.")

        symbol = item.get("symbol")
        price = item.get("close")

        if not isinstance(symbol, str) or not isinstance(price, (int, float)):
            raise ValueError("В ответе API отсутствует корректная цена акции.")

        if isinstance(price, bool) or price <= 0:
            raise ValueError(f"Некорректная цена акции {symbol}.")

        result[symbol] = price

    missing_stocks = set(stocks) - result.keys()

    if missing_stocks:
        raise ValueError(f"API не вернул цены акций: {', '.join(sorted(missing_stocks))}.")

    return result
