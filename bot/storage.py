import json
from pathlib import Path
from typing import Any

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
USERS_FILE = DATA_DIR / "users.json"


def load_users() -> dict:
    """Загружает данные пользователей."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    if not USERS_FILE.exists():
        return {}

    try:
        with USERS_FILE.open("r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, dict):
            raise ValueError("Некорректная структура файла пользователей.")

        return data

    except (json.JSONDecodeError, OSError) as error:
        raise RuntimeError("Не удалось прочитать файл пользователей.") from error


def save_users(users: dict) -> None:
    """Сохраняет данные пользователей."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    try:
        with USERS_FILE.open("w", encoding="utf-8") as file:
            json.dump(users, file, ensure_ascii=False, indent=4)
    except OSError as error:
        raise RuntimeError("Не удалось сохранить данные пользователей.") from error


def get_user(user_id: int) -> dict:
    """Возвращает профиль пользователя или создаёт новый."""
    users = load_users()
    key = str(user_id)

    if key not in users:
        users[key] = {
            "settings": {
                "goal": "Общая физическая подготовка",
                "level": "Начальный"
            },
            "workouts": []
        }
        save_users(users)

    return users[key]


def update_user_settings(user_id: int, settings: dict) -> None:
    """Обновляет настройки пользователя."""
    users = load_users()
    key = str(user_id)

    if key not in users:
        users[key] = {"settings": {}, "workouts": []}

    users[key]["settings"].update(settings)
    save_users(users)


def add_workout(user_id: int, workout: dict) -> None:
    """Добавляет тренировку в историю пользователя."""
    users = load_users()
    key = str(user_id)

    if key not in users:
        users[key] = {"settings": {}, "workouts": []}

    users[key].setdefault("workouts", []).append(workout)
    save_users(users)


def get_workouts(user_id: int) -> list:
    """Возвращает историю тренировок пользователя."""
    user = get_user(user_id)
    return user.get("workouts", [])