from pathlib import Path

import pandas as pd
import pytest

from src.utils import load_operations


def test_load_operations_success(tmp_path: Path) -> None:
    """Тест успешной загрузки операций из excel-файла"""
    # создаем тестовые данные для проверки загрузки
    test_data = pd.DataFrame(
        {
            "Дата операции": ["01.12.2026", "02.12.2026"],
            "Категория": ["Супермаркеты", "Транспорт"],
            "Сумма операции": [-1500, -250],
        }
    )

    # формируем путь к временному excel-файлу
    file_path = tmp_path / "test_operations.xlsx"

    # сохраняем тестовые данные в excel без индексов строк
    test_data.to_excel(file_path, index=False)

    # загружаем данные из файла с помощью проверяемой функции
    result = load_operations(str(file_path))

    # проверяем, что загруженные данные совпадают с исходными
    pd.testing.assert_frame_equal(result, test_data)


def test_load_operations_file_not_found(tmp_path: Path) -> None:
    """Тест обработки отсутствующего excel-файла"""
    # формируем путь к несуществующему файлу
    file_path = tmp_path / "missing.xlsx"

    # проверяем, что при отсутствии файла возникает нужное исключение
    with pytest.raises(FileNotFoundError, match="Файл не найден по заданному пути."):
        load_operations(str(file_path))
