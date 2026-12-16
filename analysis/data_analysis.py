from pathlib import Path

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import pearsonr


# Пути к файлам проекта.
BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "gym_members_exercise_tracking.csv"
FIGURES_DIR = BASE_DIR / "figures"

FIGURES_DIR.mkdir(parents=True, exist_ok=True)


def load_data() -> pd.DataFrame:
    """Загружает и проверяет исходный датасет."""
    if not DATA_FILE.exists():
        raise FileNotFoundError(
            f"Файл датасета не найден: {DATA_FILE}"
        )

    data = pd.read_csv(DATA_FILE)

    required_columns = [
        "Session_Duration (hours)",
        "Calories_Burned",
        "Workout_Type"
    ]

    missing_columns = [
        column for column in required_columns
        if column not in data.columns
    ]

    if missing_columns:
        raise ValueError(
            f"В датасете отсутствуют столбцы: {missing_columns}"
        )

    return data


def prepare_data(data: pd.DataFrame) -> pd.DataFrame:
    """Очищает данные и подготавливает их к анализу."""
    data = data.copy()

    numeric_columns = [
        "Session_Duration (hours)",
        "Calories_Burned"
    ]

    for column in numeric_columns:
        data[column] = pd.to_numeric(
            data[column],
            errors="coerce"
        )

    # Удаляем пропуски и полные дубликаты.
    data = data.dropna(subset=numeric_columns)
    data = data.drop_duplicates()

    # Исключаем некорректные значения.
    data = data[
        (data["Session_Duration (hours)"] > 0)
        & (data["Calories_Burned"] >= 0)
    ]

    if len(data) < 2:
        raise ValueError(
            "Недостаточно данных для проведения анализа."
        )

    return data


def print_statistics(data: pd.DataFrame) -> None:
    """Выводит основные статистические показатели."""
    print("\nОСНОВНАЯ ИНФОРМАЦИЯ")
    print("-" * 45)

    print(f"Количество наблюдений: {len(data)}")

    print("\nСтатистика длительности тренировок:")
    print(data["Session_Duration (hours)"].describe())

    print("\nСтатистика сожжённых калорий:")
    print(data["Calories_Burned"].describe())

    print("\nКоличество тренировок по типам:")
    print(data["Workout_Type"].value_counts())


def test_hypothesis(data: pd.DataFrame) -> None:
    """Проверяет связь длительности тренировки и калорий."""
    duration = data["Session_Duration (hours)"]
    calories = data["Calories_Burned"]

    correlation, p_value = pearsonr(duration, calories)

    print("\nПРОВЕРКА СТАТИСТИЧЕСКОЙ ГИПОТЕЗЫ")
    print("-" * 45)

    print(
        "Коэффициент корреляции Пирсона: "
        f"{correlation:.4f}"
    )
    print(f"P-value: {p_value:.6f}")

    alpha = 0.05

    if p_value < alpha:
        print(
            "Результат статистически значим "
            "(p-value < 0.05)."
        )

        if correlation > 0:
            print(
                "Обнаружена статистически значимая "
                "положительная связь."
            )
        elif correlation < 0:
            print(
                "Обнаружена статистически значимая "
                "отрицательная связь."
            )
        else:
            print("Линейная связь практически отсутствует.")
    else:
        print(
            "Статистически значимая линейная связь "
            "не подтверждена."
        )


def create_scatter_plot(data: pd.DataFrame) -> None:
    """Создаёт график зависимости калорий от длительности."""
    x = data["Session_Duration (hours)"]
    y = data["Calories_Burned"]

    plt.figure(figsize=(9, 6))
    plt.scatter(x, y, alpha=0.6, label="Тренировки")

    coefficients = np.polyfit(x, y, 1)
    trend = np.poly1d(coefficients)

    x_line = np.linspace(x.min(), x.max(), 100)
    plt.plot(
        x_line,
        trend(x_line),
        label="Линия тренда"
    )

    plt.title(
        "Зависимость сожжённых калорий от длительности тренировки"
    )
    plt.xlabel("Длительность тренировки (часы)")
    plt.ylabel("Сожжённые калории")
    plt.grid(True)
    plt.legend()
    plt.tight_layout()

    plt.savefig(
        FIGURES_DIR / "calories_duration.png",
        dpi=300
    )
    plt.show()
    plt.close()


def create_workout_plot(data: pd.DataFrame) -> None:
    """Создаёт график средних калорий по типам тренировок."""
    average_calories = (
        data.groupby("Workout_Type")["Calories_Burned"]
        .mean()
        .sort_values(ascending=False)
    )

    plt.figure(figsize=(9, 6))
    average_calories.plot(kind="bar")

    plt.title("Среднее количество калорий по типам тренировок")
    plt.xlabel("Тип тренировки")
    plt.ylabel("Среднее количество калорий")
    plt.xticks(rotation=30)
    plt.grid(axis="y")
    plt.tight_layout()

    plt.savefig(
        FIGURES_DIR / "calories_by_workout.png",
        dpi=300
    )
    plt.show()
    plt.close()


def main() -> None:
    """Запускает полный анализ датасета."""
    try:
        original_data = load_data()

        print("Исходный размер датасета:", original_data.shape)
        print(
            "Пропущенных значений:",
            original_data.isna().sum().sum()
        )
        print(
            "Полных дубликатов:",
            original_data.duplicated().sum()
        )

        data = prepare_data(original_data)

        # Сохраняем подготовленные данные.
        data.to_csv(
            BASE_DIR / "cleaned_data.csv",
            index=False
        )

        print_statistics(data)
        test_hypothesis(data)

        create_scatter_plot(data)
        create_workout_plot(data)

        print("\nАнализ успешно завершён.")
        print(f"Графики сохранены в папке: {FIGURES_DIR}")

    except (FileNotFoundError, ValueError, OSError) as error:
        print(f"Ошибка анализа: {error}")
    except Exception as error:
        print(f"Непредвиденная ошибка: {error}")


if __name__ == "__main__":
    main()
