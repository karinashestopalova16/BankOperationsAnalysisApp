import logging
from datetime import datetime
from functools import wraps
from typing import Any, Callable, overload

import pandas as pd

logger = logging.getLogger(__name__)


@overload
def save_report(
    func: Callable[..., pd.DataFrame],
    *,
    filename: str | None = None,
) -> Callable[..., pd.DataFrame]: ...


@overload
def save_report(
    func: None = None,
    *,
    filename: str | None = None,
) -> Callable[[Callable[..., pd.DataFrame]], Callable[..., pd.DataFrame]]: ...


def save_report(
    func: Callable[..., pd.DataFrame] | None = None,
    *,
    filename: str | None = None,
) -> Any:
    """Декоратор сохраняет результат отчета в JSON"""

    def decorator(report_func: Callable[..., pd.DataFrame]) -> Callable[..., pd.DataFrame]:
        @wraps(report_func)
        def wrapper(*args: Any, **kwargs: Any) -> pd.DataFrame:
            result = report_func(*args, **kwargs)

            if filename is None:
                file_name = f"report_{datetime.now():%Y%m%d_%H%M%S_%f}.json"
            else:
                file_name = filename

            result.to_json(
                file_name,
                orient="records",
                force_ascii=False,
                date_format="iso",
            )

            logger.info("Отчет сохранен в файл %s", file_name)

            return result

        return wrapper

    if func is not None:
        return decorator(func)

    return decorator


@save_report
def spending_by_category(
    transactions: pd.DataFrame,
    category: str,
    date: str | None = None,
) -> pd.DataFrame:
    """Функция возвращает расходы по выбранной категории за последние три месяца"""
    try:
        required_columns = [
            "Дата операции",
            "Статус",
            "Сумма платежа",
            "Категория",
        ]

        if not all(column in transactions.columns for column in required_columns):
            raise ValueError("В таблице отсутствуют необходимые данные.")

        operations = transactions.copy()
        operations["Дата операции"] = pd.to_datetime(
            operations["Дата операции"],
            dayfirst=True,
        )

        if date is None:
            report_date = pd.Timestamp.today().normalize()
        else:
            report_date = pd.to_datetime(date, dayfirst=True).normalize()

        start_date = report_date - pd.DateOffset(months=3)
        end_date = report_date + pd.Timedelta(days=1)

        result = operations[
            (operations["Дата операции"] >= start_date)
            & (operations["Дата операции"] < end_date)
            & (operations["Статус"] == "OK")
            & (operations["Сумма платежа"] < 0)
            & (operations["Категория"] == category)
        ].copy()

        result["Сумма платежа"] = result["Сумма платежа"].abs()

        logger.info(
            "Сформирован отчет по категории %s. Найдено операций: %d.",
            category,
            len(result),
        )

        return result

    except Exception:
        logger.exception("Ошибка при формировании отчета по категории.")
        raise
