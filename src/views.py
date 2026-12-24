import os
from datetime import datetime

import pandas as pd
import requests
from dotenv import load_dotenv

from src.utils import load_user_settings, prepare_dates


def get_greeting(date_time: str) -> str:
    """Функция, которая выводит приветствие в зависимости от времени суток"""
    hour = datetime.strptime(date_time, "%Y-%m-%d %H:%M:%S").hour

    if 6 <= hour < 12:
        return "Доброе утро"
    elif 12 <= hour < 18:
        return "Добрый день"
    elif 18 <= hour < 23:
        return "Добрый вечер"
    else:
        return "Доброй ночи"


def get_top_transactions(operations: pd.DataFrame) -> list[dict[str, str | float]]:
    """Функция, которая выводит пять самых крупных транзакций"""
    top_transactions = operations.loc[operations["Сумма платежа"] < 0].copy()

    top_transactions = top_transactions.loc[top_transactions["Сумма платежа"].abs().nlargest(5).index]

    result = []

    for _, row in top_transactions.iterrows():
        result.append(
            {
                "date": pd.to_datetime(
                    row["Дата операции"],
                    format="%d.%m.%Y %H:%M:%S",
                ).strftime("%d.%m.%Y"),
                "amount": row["Сумма платежа"],
                "category": row["Категория"],
                "description": row["Описание"],
            }
        )
    return result


def filter_operations_by_date(operations: pd.DataFrame, date: str) -> pd.DataFrame:
    """Функция, которая фильтрует операции с начала месяца по текущую дату включительно"""
    # создаем копию таблицы, чтобы не менять исходные данные
    filtered_operations = operations.copy()

    # преобразуем даты операций в формат datetime
    filtered_operations["Дата операции"] = pd.to_datetime(
        filtered_operations["Дата операции"],
        format="%d.%m.%Y %H:%M:%S",
    )

    # устанавливаем дату, которую передали в функцию
    end_date = pd.to_datetime(date)
    # получаем первое число этого же месяца
    start_date = end_date.replace(
        day=1,
        hour=0,
        minute=0,
        second=0,
        microsecond=0,
    )

    # ставим условия, чтобы оставались операции внутри нужного периода
    result = filtered_operations.loc[
        (filtered_operations["Дата операции"] >= start_date) & (filtered_operations["Дата операции"] <= end_date),
        :,
    ]

    return result


def get_cards_summary(operations: pd.DataFrame) -> list[dict[str, str | float]]:
    """Функция, которая возвращает сводную информацию о расходах и кешбэке"""
    # оставляем только успешные операции с указанием номера карты
    filtered_operations = operations.loc[
        (operations["Статус"] == "OK") & (operations["Номер карты"].notna()),
        :,
    ]

    # оставляем только операции с отрицательной суммой
    expenses = filtered_operations.loc[
        filtered_operations["Сумма платежа"] < 0,
        :,
    ].copy()

    # преобразуем суммы расходов в положительные числа
    expenses["Сумма платежа"] = expenses["Сумма платежа"].abs()

    # группируем расходы по номеру карты и считаем общую сумму
    card_totals = expenses.groupby(
        "Номер карты",
        as_index=False,
    ).agg(
        total_spent=("Сумма платежа", "sum"),
    )

    # рассчитываем кешбэк: каждые -100 руб = +1 руб.
    card_totals["cashback"] = (card_totals["total_spent"] / 100).round(2)

    # формируем список словарей для JSON
    cards = []

    for _, row in card_totals.iterrows():
        cards.append(
            {
                "last_digits": row["Номер карты"][-4:],
                "total_spent": row["total_spent"],
                "cashback": row["cashback"],
            }
        )

    return cards


def get_currency_rates() -> list[dict[str, str | float]]:
    """Функция возвращает актуальные курсы валют относительно рубля"""

    # получаем API-ключ
    load_dotenv()
    api_key = os.getenv("APILAYER_API_KEY")

    # читаем пользовательские настройки
    settings = load_user_settings()

    # получаем список валют, указанных пользователем в настройках
    currencies = settings["user_currencies"]

    # формируем API-адрес и параметры запроса
    url = "https://api.apilayer.net/exchangerate/latest"
    params = {
        "access_key": api_key,
        "symbols": ",".join(dict.fromkeys(currencies + ["RUB"])),
    }

    # отправляем запрос к API
    response = requests.get(url, params=params)
    response.raise_for_status()

    # преобразуем ответ API из JSON в словарь
    data = response.json()
    rates = data["rates"]
    base_currency = data["base"]

    result = []

    # перебираем валюты из пользовательских настроек, рассчитываем курс
    for currency in currencies:
        if currency == "RUB":
            rate = 1.0
        elif currency == base_currency:
            rate = rates["RUB"]
        elif base_currency == "RUB":
            rate = 1 / rates[currency]
        else:
            rate = rates["RUB"] / rates[currency]

        # добавляем итоговые сумму и валюту в конечный список
        result.append(
            {
                "currency": currency,
                "rate": round(rate, 2),
            }
        )

    return result


def get_stock_prices() -> list[dict[str, str | float]]:
    """Функция возвращает последние доступные цены акций"""

    load_dotenv()
    api_key = os.getenv("APILAYER_API_KEY")

    settings = load_user_settings()

    # получаем список тикеров из пользовательских настроек
    stocks = settings["user_stocks"]

    url = "https://api.apilayer.net/marketstack/v2/eod/latest"
    params = {
        "access_key": api_key,
        "symbols": ",".join(stocks),
    }

    # отправляем один запрос для всех тикеров
    response = requests.get(url, params=params)
    response.raise_for_status()
    data = response.json()["data"]

    # превращаем ответ API в словарь
    stock_prices = {item["symbol"]: item["close"] for item in data}

    result = []
    for stock in stocks:
        result.append(
            {
                "stock": stock,
                "price": stock_prices[stock],
            }
        )

    return result


def get_main_page(
    date_time: str,
    operations: pd.DataFrame,
) -> dict[str, object]:
    """Функция, формирующая данные для главной страницы"""

    # подготовка дат операций
    prepared_operations = prepare_dates(operations)

    # фильтрация операций с начала месяца по текущую дату
    filtered_operations = filter_operations_by_date(
        prepared_operations,
        date_time,
    )

    # формируем данные главной страницы
    result: dict[str, object] = {
        "greeting": get_greeting(date_time),
        "cards": get_cards_summary(filtered_operations),
        "top_transactions": get_top_transactions(filtered_operations),
        "currency_rates": get_currency_rates(),
        "stock_prices": get_stock_prices(),
    }

    return result
