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

        # проверяем, что все нужные столбцы присутствуют в табоице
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
