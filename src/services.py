import logging

import pandas as pd

from src.utils import prepare_dates

# создаем логгер для записи событий работы сервиса
logger = logging.getLogger(__name__)


def get_profitable_categories(data: pd.DataFrame, year: int, month: int) -> dict[str, float]:
    """Функция, которая рассчитывает потенциальный кешбэк по категориям за выбранный месяц"""

    try:
        # определяем столбцы, которые необходимы для расчета
        required_columns = ["Дата операции", "Дата платежа", "Статус", "Сумма платежа", "Категория"]

        # проверяем, что все нужные столбцы присутствуют в таблице
        if not all(column in data.columns for column in required_columns):
            raise ValueError("В таблице отсутствуют необходимые данные.")

        # подготавливаем даты
        operations = prepare_dates(data)

        # оставляем необходимые операции за выбранный месяц и год
        operations = operations[
            (operations["Дата операции"].dt.year == year)
            & (operations["Дата операции"].dt.month == month)
            & (operations["Статус"] == "OK")
            & (operations["Сумма платежа"] < 0)
        ].copy()

        # исключаем операции, у которых не указана категория
        operations = operations.dropna(subset=["Категория"])

        # преобразуем отрицательные суммы
        operations["Расходы"] = operations["Сумма платежа"].abs()

        # группируем расходы по категориям и суммируем их
        expenses_by_category = operations.groupby("Категория")["Расходы"].sum()

        # рассчитываем потенциальный кешбэк по ставке 5%
        cashback_by_category = expenses_by_category * 0.05

        # формируем итоговый словарь
        result = {
            category: int(cashback) if cashback.is_integer() else round(float(cashback), 2)
            for category, cashback in cashback_by_category.items()
        }

        # записываем успешное выполнение расчета
        logger.info(
            "Расчет потенциального кешбэка за %02d.%d завершен.",
            month,
            year,
        )

        return result

    # записываем сообщение об ошибке
    except Exception:
        logger.exception("Ошибка при расчете данного кешбэка.")
        raise


def simple_search(operations: pd.DataFrame, search_query: str) -> str:
    """Функция, которая ищет операции по описанию или категории"""

    try:
        required_columns = ["Описание", "Категория"]

        if not all(column in operations.columns for column in required_columns):
            raise ValueError("В таблице отсутствуют необходимые данные.")

        logger.info("Выполняется поиск транзакций по запросу %s", search_query)

        description_match = operations["Описание"].str.contains(
            search_query,
            case=False,
            na=False,
            regex=False,
        )

        category_match = operations["Категория"].str.contains(
            search_query,
            case=False,
            na=False,
            regex=False,
        )

        result = operations[description_match | category_match]

        logger.info("По запросу найдено транзакций: %s", len(result))

        return result[
            [
                "Дата операции",
                "Категория",
                "Описание",
                "Сумма платежа",
                "Валюта платежа",
            ]
        ].to_json(
            orient="records",
            force_ascii=False,
            date_format="iso",
        )

    except Exception:
        logger.exception("Ошибка при поиске транзакций.")
        raise
