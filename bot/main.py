
import logging

from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)
from telegram.request import HTTPXRequest

from bot.config import BOT_TOKEN
from bot.handlers import (
    start,
    help_command,
    profile,
    exercises,
    workout,
    progress,
    add,
    settings,
    handle_text
)


# Настройка журналирования.
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)

logger = logging.getLogger(__name__)


async def error_handler(
    update: object,
    context: ContextTypes.DEFAULT_TYPE
) -> None:
    """Обрабатывает ошибки во время работы бота."""
    logger.error(
        "Ошибка при обработке обновления:",
        exc_info=context.error
    )


def main() -> None:
    """Создаёт и запускает Telegram-бота."""

    request = HTTPXRequest(
        connect_timeout=30,
        read_timeout=30,
        write_timeout=30,
        pool_timeout=30
    )

    updates_request = HTTPXRequest(
        connect_timeout=30,
        read_timeout=40,
        write_timeout=30,
        pool_timeout=30
    )

    application = (
        ApplicationBuilder()
        .token(BOT_TOKEN)
        .request(request)
        .get_updates_request(updates_request)
        .build()
    )

    # Регистрация команд.
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("profile", profile))
    application.add_handler(CommandHandler("exercises", exercises))
    application.add_handler(CommandHandler("workout", workout))
    application.add_handler(CommandHandler("progress", progress))
    application.add_handler(CommandHandler("add", add))
    application.add_handler(CommandHandler("settings", settings))

    # Обработка текстовых сообщений и кнопок.
    application.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            handle_text
        )
    )

    # Обработка ошибок.
    application.add_error_handler(error_handler)

    logger.info("FitTrack запущен!")

    application.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        logger.info("Бот остановлен пользователем.")
    except Exception:
        logger.exception("Ошибка при запуске бота.")
