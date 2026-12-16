from datetime import datetime

from telegram import Update
from telegram.ext import ContextTypes

from bot.api import search_exercises, APIError
from bot.storage import (
    get_user,
    update_user_settings,
    add_workout,
    get_workouts
)
from bot.validators import (
    validate_exercise_name,
    validate_duration,
    validate_calories
)
from bot.keyboards import main_keyboard


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message is None:
        return

    get_user(update.effective_user.id)

    await update.message.reply_text(
        "Привет! Я FitTrack — твой помощник по тренировкам.\n\n"
        "Я помогу найти упражнения, составить план и "
        "отслеживать твой прогресс.\n\n"
        "Выбери действие на клавиатуре или введи /help.",
        reply_markup=main_keyboard()
    )


async def help_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
) -> None:
    if update.message is None:
        return

    await update.message.reply_text(
        "КОМАНДЫ FITTRACK\n\n"
        "/start — запуск бота\n"
        "/help — список команд\n"
        "/profile — мой профиль\n"
        "/exercises — поиск упражнений\n"
        "/workout — пример тренировки\n"
        "/add — добавить тренировку\n"
        "/progress — просмотр прогресса\n"
        "/settings — настройки профиля"
    )


async def profile(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
) -> None:
    if update.message is None:
        return

    user = get_user(update.effective_user.id)
    settings = user.get("settings", {})
    workouts = user.get("workouts", [])

    await update.message.reply_text(
        "ТВОЙ ПРОФИЛЬ\n\n"
        f"Цель: {settings.get('goal', 'Не указана')}\n"
        f"Уровень: {settings.get('level', 'Не указан')}\n"
        f"Всего тренировок: {len(workouts)}"
    )


async def exercises(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
) -> None:
    if update.message is None:
        return

    context.user_data["state"] = "waiting_exercise_search"

    await update.message.reply_text(
        "Введи название упражнения на английском языке.\n"
        "Например: push up, squat или plank."
    )


async def workout(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
) -> None:
    if update.message is None:
        return

    await update.message.reply_text(
        "ПРИМЕР ТРЕНИРОВКИ\n\n"
        "1. Приседания — 3 подхода по 12 повторений\n"
        "2. Отжимания — 3 подхода по 10 повторений\n"
        "3. Планка — 3 подхода по 30 секунд\n"
        "4. Выпады — 3 подхода по 10 повторений\n\n"
        "Перед тренировкой выполни разминку. "
        "Подбирай нагрузку с учётом своей подготовки."
    )


async def progress(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
) -> None:
    if update.message is None:
        return

    workouts = get_workouts(update.effective_user.id)

    if not workouts:
        await update.message.reply_text(
            "Пока тренировок нет. Используй /add, чтобы записать первую."
        )
        return

    total_duration = sum(item["duration"] for item in workouts)
    total_calories = sum(item["calories"] for item in workouts)

    message = (
        "ТВОЙ ПРОГРЕСС\n\n"
        f"Количество тренировок: {len(workouts)}\n"
        f"Общее время: {total_duration} минут\n"
        f"Потрачено калорий: {total_calories}\n\n"
        "Последние тренировки:\n"
    )

    for item in workouts[-5:][::-1]:
        message += (
            f"\n{item['date']} — {item['exercise']}\n"
            f"Время: {item['duration']} мин., "
            f"калории: {item['calories']}\n"
        )

    await update.message.reply_text(message)


async def add(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
) -> None:
    if update.message is None:
        return

    context.user_data["state"] = "waiting_workout_exercise"

    await update.message.reply_text(
        "Добавление тренировки.\n\n"
        "Введи название упражнения."
    )


async def settings(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
) -> None:
    if update.message is None:
        return

    context.user_data["state"] = "waiting_goal"

    await update.message.reply_text(
        "Введи свою фитнес-цель.\n"
        "Например: набор мышечной массы, похудение "
        "или общая физическая подготовка."
    )


async def handle_text(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
) -> None:
    if update.message is None or update.effective_user is None:
        return

    text = update.message.text.strip()
    state = context.user_data.get("state")
    user_id = update.effective_user.id

    if text == "Упражнения":
        await exercises(update, context)
        return

    if text == "Тренировка":
        await workout(update, context)
        return

    if text == "Мой профиль":
        await profile(update, context)
        return

    if text == "Мой прогресс":
        await progress(update, context)
        return

    if text == "Настройки":
        await settings(update, context)
        return

    if text == "Помощь":
        await help_command(update, context)
        return

    if state == "waiting_exercise_search":
        try:
            query = validate_exercise_name(text)
            results = search_exercises(query)

            if not results:
                await update.message.reply_text(
                    "Упражнения не найдены. Попробуй другое название."
                )
                return

            message = "НАЙДЕННЫЕ УПРАЖНЕНИЯ\n\n"

            for item in results[:10]:
                description = item["description"]
                if len(description) > 250:
                    description = description[:250] + "..."

                message += (
                    f"• {item['name']}\n"
                    f"{description or 'Описание отсутствует.'}\n\n"
                )

            context.user_data.pop("state", None)
            await update.message.reply_text(message)

        except ValueError as error:
            await update.message.reply_text(str(error))
        except APIError as error:
            await update.message.reply_text(str(error))
        return

    if state == "waiting_workout_exercise":
        try:
            exercise = validate_exercise_name(text)
            context.user_data["new_workout"] = {
                "exercise": exercise
            }
            context.user_data["state"] = "waiting_duration"

            await update.message.reply_text(
                "Сколько минут длилась тренировка?"
            )
        except ValueError as error:
            await update.message.reply_text(str(error))
        return

    if state == "waiting_duration":
        try:
            duration = validate_duration(text)
            context.user_data["new_workout"]["duration"] = duration
            context.user_data["state"] = "waiting_calories"

            await update.message.reply_text(
                "Сколько калорий было потрачено?"
            )
        except ValueError as error:
            await update.message.reply_text(str(error))
        return

    if state == "waiting_calories":
        try:
            calories = validate_calories(text)
            workout_data = context.user_data["new_workout"]

            workout_data["calories"] = calories
            workout_data["date"] = datetime.now().strftime("%d.%m.%Y")

            add_workout(user_id, workout_data)

            context.user_data.pop("new_workout", None)
            context.user_data.pop("state", None)

            await update.message.reply_text(
                "Тренировка успешно сохранена!\n\n"
                f"Упражнение: {workout_data['exercise']}\n"
                f"Продолжительность: {workout_data['duration']} мин.\n"
                f"Калории: {workout_data['calories']}"
            )
        except ValueError as error:
            await update.message.reply_text(str(error))
        return

    if state == "waiting_goal":
        if not text:
            await update.message.reply_text("Цель не может быть пустой.")
            return

        if len(text) > 100:
            await update.message.reply_text(
                "Слишком длинная цель. Максимум 100 символов."
            )
            return

        update_user_settings(user_id, {"goal": text})
        context.user_data.pop("state", None)

        await update.message.reply_text(
            f"Цель сохранена: {text}"
        )
        return

    await update.message.reply_text(
        "Не понял команду. Используй кнопки меню или /help."
    )
