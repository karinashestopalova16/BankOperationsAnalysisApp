import pytest

from src.views import get_greeting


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
