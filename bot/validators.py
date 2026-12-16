def validate_exercise_name(value: str) -> str:
    """Проверяет название упражнения."""
    value = value.strip()

    if not value:
        raise ValueError("Название упражнения не может быть пустым.")

    if len(value) > 100:
        raise ValueError("Название упражнения слишком длинное.")

    return value


def validate_duration(value: str) -> int:
    """Проверяет продолжительность тренировки."""
    try:
        duration = int(value)
    except ValueError as error:
        raise ValueError("Продолжительность должна быть целым числом.") from error

    if not 1 <= duration <= 600:
        raise ValueError("Продолжительность должна быть от 1 до 600 минут.")

    return duration


def validate_calories(value: str) -> int:
    """Проверяет количество потраченных калорий."""
    try:
        calories = int(value)
    except ValueError as error:
        raise ValueError("Количество калорий должно быть целым числом.") from error

    if not 0 <= calories <= 10000:
        raise ValueError("Количество калорий должно быть от 0 до 10000.")

    return calories