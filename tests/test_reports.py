from pathlib import Path

import pandas as pd
import pytest

from src.reports import save_report, spending_by_category


@pytest.fixture
def transactions() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "Дата операции": [
                "29.01.2024 12:00:00",
                "30.01.2024 12:00:00",
                "15.02.2024 10:00:00",
                "20.03.2024 18:00:00",
                "30.04.2024 21:00:00",
                "01.05.2024 09:00:00",
            ],
            "Статус": [
                "OK",
                "OK",
                "FAILED",
                "OK",
                "OK",
                "OK",
            ],
            "Сумма платежа": [
                -100,
                -200,
                -300,
                500,
                -400,
                -600,
            ],
            "Категория": [
                "Супермаркеты",
                "Супермаркеты",
                "Супермаркеты",
                "Кафе",
                "Супермаркеты",
                "Супермаркеты",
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


def test_spending_by_category(
    transactions: pd.DataFrame,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Тест-проверка отбора расходов по выбранной категории"""
    monkeypatch.chdir(tmp_path)

    result = spending_by_category(
        transactions,
        category="Супермаркеты",
        date="30.04.2024",
    )

    assert len(result) == 2
    assert result["Описание"].tolist() == ["Покупка 2", "Покупка 5"]
    assert result["Сумма платежа"].tolist() == [200, 400]


def test_spending_by_category_missing_columns(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Тест-проверка обработки таблицы с отсутствующими столбцами"""
    monkeypatch.chdir(tmp_path)

    operations = pd.DataFrame({"Описание": ["Покупка"]})

    with pytest.raises(ValueError, match="В таблице отсутствуют необходимые данные."):
        spending_by_category(
            operations,
            category="Супермаркеты",
            date="30.04.2024",
        )


def test_spending_category_empty_result(
    transactions: pd.DataFrame,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Тест-проверка возврата пустого результата при отсутствии категории"""
    monkeypatch.chdir(tmp_path)

    result = spending_by_category(
        transactions,
        category="Одежда",
        date="30.04.2024",
    )

    assert result.empty


def test_spending_category_default_date(
    transactions: pd.DataFrame,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Тест-проверка использования текущей даты по умолчанию"""
    monkeypatch.chdir(tmp_path)

    result = spending_by_category(
        transactions,
        category="Супермаркеты",
    )

    assert isinstance(result, pd.DataFrame)
    assert result.empty


def test_save_report_with_custom_filename(
    transactions: pd.DataFrame,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Тест-проверка сохранения отчета с заданным именем файла"""
    monkeypatch.chdir(tmp_path)

    @save_report(filename="custom_report.json")
    def test_report() -> pd.DataFrame:
        return transactions

    result = test_report()

    assert (tmp_path / "custom_report.json").exists()
    assert pd.read_json(tmp_path / "custom_report.json").equals(result)
