from telegram import ReplyKeyboardMarkup, KeyboardButton


def main_keyboard() -> ReplyKeyboardMarkup:
    keyboard = [
        [
            KeyboardButton("Упражнения"),
            KeyboardButton("Тренировка")
        ],
        [
            KeyboardButton("Мой профиль"),
            KeyboardButton("Мой прогресс")
        ],
        [
            KeyboardButton("Настройки"),
            KeyboardButton("Помощь")
        ]
    ]

    return ReplyKeyboardMarkup(
        keyboard,
        resize_keyboard=True
    )