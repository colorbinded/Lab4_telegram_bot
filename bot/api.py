import requests

API_URL = "https://wger.de/api/v2"


class APIError(Exception):
    """Ошибка при обращении к API упражнений."""


def search_exercises(query: str) -> list:
    """Ищет упражнения по названию через wger API."""
    query = query.strip()

    if not query:
        raise ValueError("Введите название упражнения.")

    try:
        response = requests.get(
            f"{API_URL}/exerciseinfo/",
            params={"limit": 100},
            timeout=20
        )
        response.raise_for_status()
        data = response.json()

    except requests.exceptions.Timeout as error:
        raise APIError("Сервер упражнений не ответил вовремя.") from error
    except requests.exceptions.RequestException as error:
        raise APIError("Не удалось подключиться к серверу упражнений.") from error
    except ValueError as error:
        raise APIError("Сервер вернул некорректные данные.") from error

    exercises = data.get("results", [])

    if not isinstance(exercises, list):
        raise APIError("Получен неожиданный формат данных.")

    found = []

    for exercise in exercises:
        translations = exercise.get("translations", [])

        for translation in translations:
            name = translation.get("name", "")

            if query.casefold() in name.casefold():
                found.append({
                    "id": exercise.get("id"),
                    "name": name,
                    "description": translation.get("description", ""),
                    "category": exercise.get("category", {}).get("name", "")
                    if isinstance(exercise.get("category"), dict)
                    else ""
                })
                break

    return found
