import runpy

import pandas as pd
from _pytest.capture import CaptureFixture
from pytest import MonkeyPatch

from src.main import main, show_menu


def test_show_menu(capsys: CaptureFixture[str]) -> None:
    """Тестирование отображения меню приложения"""

    show_menu()

    captured = capsys.readouterr()

    assert "АНАЛИЗ БАНКОВСКИХ ОПЕРАЦИЙ" in captured.out
    assert "1. Главная" in captured.out
    assert "2. Выгодные категории для повышенного кешбэка" in captured.out
    assert "3. Поиск операций" in captured.out
    assert "4. Отчет по расходам" in captured.out
    assert "0. Выход" in captured.out


def test_main_exit(monkeypatch: MonkeyPatch, capsys: CaptureFixture[str]) -> None:
    """Тестирование выхода из приложения"""

    monkeypatch.setattr("src.main.load_operations", lambda _: None)
    monkeypatch.setattr("builtins.input", lambda _: "0")

    main()

    captured = capsys.readouterr()

    assert "Работа приложения завершена." in captured.out


def test_main_invalid_choice(monkeypatch: MonkeyPatch, capsys: CaptureFixture[str]) -> None:
    """Тестирование обработки некорректного пункта меню"""

    monkeypatch.setattr("src.main.load_operations", lambda _: None)
    inputs = iter(["5", "0"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    main()

    captured = capsys.readouterr()

    assert "Некорректный пункт меню. Попробуйте еще раз." in captured.out
    assert "Работа приложения завершена." in captured.out


def test_main_page_choice(monkeypatch: MonkeyPatch, capsys: CaptureFixture[str]) -> None:
    """Тестирование выбора главной страницы"""

    monkeypatch.setattr("src.main.load_operations", lambda _: "operations")
    monkeypatch.setattr(
        "src.main.get_main_page",
        lambda date_time, operations: {"greeting": "Доброе утро"},
    )

    inputs = iter(["1", "0"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    main()

    captured = capsys.readouterr()

    assert '"greeting": "Доброе утро"' in captured.out
    assert "Работа приложения завершена." in captured.out


def test_main_profitable_categories_choice(monkeypatch: MonkeyPatch, capsys: CaptureFixture[str]) -> None:
    """Тестирование выбора выгодных категорий кешбэка"""

    monkeypatch.setattr("src.main.load_operations", lambda _: "operations")

    def mock_get_profitable_categories(operations: str, year: int, month: int) -> dict[str, float]:
        assert operations == "operations"
        assert year == 2021
        assert month == 12
        return {"Супермаркеты": 150.0}

    monkeypatch.setattr(
        "src.main.get_profitable_categories",
        mock_get_profitable_categories,
    )

    inputs = iter(["2", "2021", "12", "0"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    main()

    captured = capsys.readouterr()

    assert '"Супермаркеты": 150.0' in captured.out
    assert "Работа приложения завершена." in captured.out


def test_main_search_choice(monkeypatch: MonkeyPatch, capsys: CaptureFixture[str]) -> None:
    """Тестирование поиска операций"""

    monkeypatch.setattr("src.main.load_operations", lambda _: "operations")
    monkeypatch.setattr(
        "src.main.simple_search",
        lambda operations, search_query: '{"Результат": "Найдено"}',
    )

    inputs = iter(["3", "Супермаркет", "0"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    main()

    captured = capsys.readouterr()

    assert '{"Результат": "Найдено"}' in captured.out
    assert "Работа приложения завершена." in captured.out


def test_main_report_choice(monkeypatch: MonkeyPatch, capsys: CaptureFixture[str]) -> None:
    """Тестирование формирования отчета по расходам"""

    monkeypatch.setattr("src.main.load_operations", lambda _: "operations")

    def mock_spending_by_category(operations: str, category: str) -> pd.DataFrame:
        assert operations == "operations"
        assert category == "Супермаркеты"
        return pd.DataFrame()

    monkeypatch.setattr(
        "src.main.spending_by_category",
        mock_spending_by_category,
    )

    inputs = iter(["4", "Супермаркеты", "0"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    main()

    captured = capsys.readouterr()

    assert "За выбранный период расходов по этой категории не найдено." in captured.out
    assert "Работа приложения завершена." in captured.out


def test_main_report_choice_with_results(
    monkeypatch: MonkeyPatch,
    capsys: CaptureFixture[str],
) -> None:
    """Тестирование вывода отчета с найденными расходами"""

    monkeypatch.setattr("src.main.load_operations", lambda _: "operations")

    report_data = pd.DataFrame(
        [
            {
                "Дата операции": "01.12.2021",
                "Категория": "Супермаркеты",
                "Описание": "Покупка продуктов",
                "Сумма платежа": 1500.0,
                "Валюта платежа": "RUB",
            }
        ]
    )

    monkeypatch.setattr(
        "src.main.spending_by_category",
        lambda operations, category: report_data,
    )

    inputs = iter(["4", "Супермаркеты", "0"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    main()

    captured = capsys.readouterr()

    assert "Покупка продуктов" in captured.out
    assert "1500.0" in captured.out
    assert "Работа приложения завершена." in captured.out


def test_main_module_execution(monkeypatch: MonkeyPatch) -> None:
    """Тестирование запуска приложения как главного модуля"""

    monkeypatch.setattr("builtins.input", lambda _: "0")
    monkeypatch.setattr(
        "src.utils.load_operations",
        lambda _: None,
    )

    runpy.run_path("src/main.py", run_name="__main__")
