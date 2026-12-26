import json
import logging

import pandas as pd

from src.utils import prepare_dates

# Создаем логгер для записи событий работы сервиса
logger = logging.getLogger(__name__)


def get_profitable_categories(
    data: pd.DataFrame,
    year: int,
    month: int,
) -> str:
    """Рассчитывает потенциальный кешбэк по категориям за выбранный месяц."""

    try:
        required_columns = [
            "Дата операции",
            "Дата платежа",
            "Статус",
            "Сумма платежа",
            "Категория",
        ]

        if not all(column in data.columns for column in required_columns):
            raise ValueError("В таблице отсутствуют необходимые данные.")

        # Подготавливаем даты
        operations = prepare_dates(data)

        # Отбираем успешные расходные операции за выбранный месяц
        operations = operations[
            (operations["Дата операции"].dt.year == year)
            & (operations["Дата операции"].dt.month == month)
            & (operations["Статус"] == "OK")
            & (operations["Сумма платежа"] < 0)
        ].copy()

        # Исключаем операции без категории
        operations = operations.dropna(subset=["Категория"])

        # Преобразуем отрицательные суммы расходов в положительные
        operations["Расходы"] = operations["Сумма платежа"].abs()

        # Группируем расходы по категориям
        expenses_by_category = operations.groupby("Категория")["Расходы"].sum()

        # Рассчитываем потенциальный кешбэк по ставке 5%
        cashback_by_category = expenses_by_category * 0.05

        # Сортируем категории по размеру кешбэка
        sorted_categories = cashback_by_category.sort_values(ascending=False)

        # Формируем итоговый словарь
        result = {
            category: (int(cashback) if cashback.is_integer() else round(float(cashback), 2))
            for category, cashback in sorted_categories.items()
        }

        logger.info(
            "Расчет потенциального кешбэка за %02d.%d завершен.",
            month,
            year,
        )

        # Преобразуем результат в JSON
        return json.dumps(result, ensure_ascii=False)

    except Exception:
        logger.exception("Ошибка при расчете потенциального кешбэка.")
        raise


def simple_search(operations: pd.DataFrame, search_query: str) -> str:
    """Ищет операции по описанию или категории."""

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


def search_phone_numbers(operations: pd.DataFrame) -> str:
    """Находит транзакции, содержащие мобильные номера в описании."""

    try:
        if "Описание" not in operations.columns:
            raise ValueError("В таблице отсутствует столбец «Описание».")

        logger.info("Выполняется поиск транзакций по телефонным номерам.")

        # Регулярное выражение для поиска российских мобильных номеров
        phone_pattern = r"(?<!\d)(?:\+7|8)[\s(.-]*" r"(?:\d[\s().-]*){8,9}\d(?!\d)"

        # Ищем номера телефонов в описаниях операций
        phone_match = operations["Описание"].str.contains(
            phone_pattern,
            case=False,
            na=False,
            regex=True,
        )

        result = operations[phone_match]

        logger.info(
            "Поиск телефонных номеров завершен. Найдено транзакций: %s",
            len(result),
        )

        # Возвращаем все найденные транзакции в формате JSON
        return result.to_json(
            orient="records",
            force_ascii=False,
            date_format="iso",
        )

    except Exception:
        logger.exception("Ошибка при поиске транзакций по телефонным номерам.")
        raise
