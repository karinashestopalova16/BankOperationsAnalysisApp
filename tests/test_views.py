import pandas as pd
import pytest

from src.views import filter_operations_by_date, get_greeting, get_top_transactions


@pytest.mark.parametrize(
    "time, expected",
    [
        ("06:00:00", "Доброе утро"),
        ("11:59:59", "Доброе утро"),
        ("12:00:00", "Добрый день"),
        ("17:59:59", "Добрый день"),
        ("18:00:00", "Добрый вечер"),
        ("22:59:59", "Добрый вечер"),
        ("23:00:00", "Доброй ночи"),
        ("05:59:59", "Доброй ночи"),
    ],
)
def test_get_greeting(time: str, expected: str) -> None:
    """Тест функции вывода приветствия, основанного на времени"""
    assert get_greeting(time) == expected


def test_get_top_transactions() -> None:
    """Тест функции проверки получения пять самых крупных транзакций"""
    operations = pd.DataFrame(
        {
            "Дата операции": [
                "01.12.2026 10:00:00",
                "02.12.2026 11:00:00",
                "03.12.2026 12:00:00",
                "04.12.2026 13:00:00",
                "05.12.2026 14:00:00",
                "06.12.2026 15:00:00",
            ],
            "Сумма платежа": [100, 500, 200, 900, 300, 700],
            "Категория": [
                "Продукты",
                "Транспорт",
                "Кафе",
                "Покупки",
                "Аптеки",
                "Развлечения",
            ],
            "Описание": [
                "Покупка 1",
                "Покупка 2",
                "Покупка 3",
                "Покупка 4",
                "Покупка 5",
                "Покупка 6",
            ],
        }
    )

    result = get_top_transactions(operations)

    assert len(result) == 5
    assert [item["amount"] for item in result] == [900, 700, 500, 300, 200]
    assert result[0] == {
        "date": "04.12.2026",
        "amount": 900,
        "category": "Покупки",
        "description": "Покупка 4",
    }


def test_filter_operations_by_date() -> None:
    """Тест функции, которая фильрует операции с начала месяца по текущую дату"""
    operations = pd.DataFrame(
        {
            "Дата операции": [
                "30.11.2026 10:00:00",
                "01.12.2026 09:00:00",
                "15.12.2026 12:00:00",
                "22.12.2026 18:00:00",
                "23.12.2026 10:00:00",
            ],
            "Сумма платежа": [100, 200, 300, 400, 500],
        }
    )

    result = filter_operations_by_date(operations, "2026-12-22 23:59:59")

    assert len(result) == 3
    assert result["Сумма платежа"].tolist() == [200, 300, 400]
