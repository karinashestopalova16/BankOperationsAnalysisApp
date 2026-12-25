import os
from typing import Any

import requests
from dotenv import load_dotenv


def fetch_currency_rates(currencies: list[str]) -> dict[str, Any]:
    """Функция, которая получает данные о курсах валют с внешнего API"""

    load_dotenv()
    api_key = os.getenv("APILAYER_API_KEY")

    url = "https://api.apilayer.net/exchangerate/latest"
    params = {
        "access_key": api_key,
        "symbols": ",".join(dict.fromkeys(currencies + ["RUB"])),
    }

    response = requests.get(url, params=params)
    response.raise_for_status()

    data = response.json()

    if not isinstance(data, dict):
        raise ValueError("Некорректный формат ответа API курсов валют.")

    return data


def fetch_stock_prices(stocks: list[str]) -> dict[str, Any]:
    """Функция, которая получает доступные цены акций от внешнего API"""

    load_dotenv()
    api_key = os.getenv("APILAYER_API_KEY")

    url = "https://api.apilayer.net/marketstack/v2/eod/latest"
    params = {
        "access_key": api_key,
        "symbols": ",".join(stocks),
    }

    response = requests.get(url, params=params)
    response.raise_for_status()

    data = response.json()["data"]

    return {item["symbol"]: item["close"] for item in data}
