def get_greeting(time: str) -> str:
    """Функция, которая выводит приветствие в зависимости от времени суток"""
    hour = int(time[:2])

    if 6 <= hour < 12:
        return "Доброе утро"
    elif 12 <= hour < 18:
        return "Добрый день"
    elif 18 <= hour < 23:
        return "Добрый вечер"
    else:
        return "Доброй ночи"
