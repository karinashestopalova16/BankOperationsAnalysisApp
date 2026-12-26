from datetime import datetime

import pandas as pd

from src.external_api import fetch_currency_rates, fetch_stock_prices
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
    filtered_operations = operations.copy()

    filtered_operations["Дата операции"] = pd.to_datetime(
        filtered_operations["Дата операции"],
        format="%d.%m.%Y %H:%M:%S",
    )

    end_date = pd.to_datetime(date)
    start_date = end_date.replace(
        day=1,
        hour=0,
        minute=0,
        second=0,
        microsecond=0,
    )

    result = filtered_operations.loc[
        (filtered_operations["Дата операции"] >= start_date) & (filtered_operations["Дата операции"] <= end_date),
        :,
    ]

    return result


def get_cards_summary(operations: pd.DataFrame) -> list[dict[str, str | float]]:
    """Функция, которая возвращает сводную информацию о расходах и кешбэке"""
    filtered_operations = operations.loc[
        (operations["Статус"] == "OK") & (operations["Номер карты"].notna()),
        :,
    ]

    expenses = filtered_operations.loc[
        filtered_operations["Сумма платежа"] < 0,
        :,
    ].copy()

    expenses["Сумма платежа"] = expenses["Сумма платежа"].abs()

    card_totals = expenses.groupby(
        "Номер карты",
        as_index=False,
    ).agg(
        total_spent=("Сумма платежа", "sum"),
    )

    card_totals["cashback"] = (card_totals["total_spent"] / 100).round(2)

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


def get_expenses(operations: pd.DataFrame) -> dict[str, int]:
    """Функция возвращает топ-7 категорий расходов, остальные категории,
    переводы и наличные"""

    expenses = operations.loc[(operations["Статус"] == "OK") & (operations["Сумма платежа"] < 0)].copy()

    expenses["Сумма платежа"] = expenses["Сумма платежа"].abs()

    transfers = expenses.loc[expenses["Категория"] == "Переводы"]
    cash = expenses.loc[expenses["Категория"] == "Наличные"]

    other_expenses = expenses.loc[~expenses["Категория"].isin(["Переводы", "Наличные"])]

    category_totals = other_expenses.groupby("Категория")["Сумма платежа"].sum().sort_values(ascending=False)

    top_categories = category_totals.head(7)
    remaining_categories = category_totals.iloc[7:]

    result = {str(category): int(round(amount)) for category, amount in top_categories.items()}

    result["Остальное"] = int(round(remaining_categories.sum()))
    result["Переводы"] = int(round(transfers["Сумма платежа"].sum()))
    result["Наличные"] = int(round(cash["Сумма платежа"].sum()))

    return result


def get_incomes(operations: pd.DataFrame) -> dict[str, int]:
    """Функция возвращает доходы по категориям"""

    incomes = operations.loc[(operations["Статус"] == "OK") & (operations["Сумма платежа"] > 0)].copy()

    result = incomes.groupby("Категория")["Сумма платежа"].sum()

    return {str(category): int(amount) for category, amount in result.round(0).items()}


def get_currency_rates() -> list[dict[str, str | float]]:
    """Функция возвращает актуальные курсы валют относительно рубля"""
    settings = load_user_settings()
    currencies = settings["user_currencies"]

    data = fetch_currency_rates(currencies)
    rates = data["rates"]
    base_currency = data["base"]

    result = []

    for currency in currencies:
        if currency == "RUB":
            rate = 1.0
        elif currency == base_currency:
            rate = rates["RUB"]
        elif base_currency == "RUB":
            rate = 1 / rates[currency]
        else:
            rate = rates["RUB"] / rates[currency]

        result.append(
            {
                "currency": currency,
                "rate": round(rate, 2),
            }
        )

    return result


def get_stock_prices() -> list[dict[str, str | float]]:
    """Функция возвращает последние доступные цены акций"""
    settings = load_user_settings()
    stocks = settings["user_stocks"]

    stock_prices = fetch_stock_prices(stocks)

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

    prepared_operations = prepare_dates(operations)

    filtered_operations = filter_operations_by_date(
        prepared_operations,
        date_time,
    )

    api_errors = {}

    try:
        currency_rates = get_currency_rates()
    except (RuntimeError, ValueError) as error:
        currency_rates = []
        api_errors["currency_rates"] = str(error)

    try:
        stock_prices = get_stock_prices()
    except (RuntimeError, ValueError) as error:
        stock_prices = []
        api_errors["stock_prices"] = str(error)

    result: dict[str, object] = {
        "greeting": get_greeting(date_time),
        "cards": get_cards_summary(filtered_operations),
        "top_transactions": get_top_transactions(filtered_operations),
        "expenses": get_expenses(filtered_operations),
        "incomes": get_incomes(filtered_operations),
        "currency_rates": currency_rates,
        "stock_prices": stock_prices,
        "api_errors": api_errors,
    }

    return result
