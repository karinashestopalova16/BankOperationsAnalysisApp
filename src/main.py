import json
from datetime import datetime

from src.reports import spending_by_category
from src.services import get_profitable_categories, simple_search
from src.utils import load_operations
from src.views import get_main_page


def show_menu() -> None:
    """Функция, выводящая меню приложения"""

    print("\n" + "=" * 40)
    print("АНАЛИЗ БАНКОВСКИХ ОПЕРАЦИЙ")
    print("=" * 40)
    print("1. Главная")
    print("2. Выгодные категории для повышенного кешбэка")
    print("3. Поиск операций")
    print("4. Отчет по расходам")
    print("0. Выход")
    print("=" * 40)


def main() -> None:
    """Главная функция приложения"""

    operations = load_operations("data/bank_operations.xlsx")

    while True:
        show_menu()
        choice = input("Выберите пункт меню: ")

        if choice == "1":
            date_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            main_page = get_main_page(date_time, operations)

            print(json.dumps(main_page, ensure_ascii=False, indent=4))

        elif choice == "2":
            year = int(input("Введите год: "))
            month = int(input("Введите месяц (1-12): "))

            profitable_categories = get_profitable_categories(operations, year, month)

            print(json.dumps(profitable_categories, ensure_ascii=False, indent=4))

        elif choice == "3":
            search_query = input("Введите поисковый запрос: ")

            search_result = simple_search(operations, search_query)

            print(search_result)

        elif choice == "4":
            category = input("Введите категорию расходов: ")

            report_result = spending_by_category(operations, category)

            if report_result.empty:
                print("За выбранный период расходов по этой категории не найдено.")
            else:
                print(
                    report_result[
                        [
                            "Дата операции",
                            "Категория",
                            "Описание",
                            "Сумма платежа",
                            "Валюта платежа",
                        ]
                    ].to_string(index=False)
                )

        elif choice == "0":
            print("Работа приложения завершена.")
            break
        else:
            print("Некорректный пункт меню. Попробуйте еще раз.")


if __name__ == "__main__":
    main()
