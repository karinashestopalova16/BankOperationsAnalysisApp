import pandas as pd


def get_greeting(time: str) -> str:
    """Функция, которая выводит приветствие в зависимости от времени суток"""
    hour = int(time[:2])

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
    top_transactions = operations.nlargest(5, "Сумма платежа")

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
    result = filtered_operations[
        (filtered_operations["Дата операции"] >= start_date) & (filtered_operations["Дата операции"] <= end_date)
    ]

    return result
