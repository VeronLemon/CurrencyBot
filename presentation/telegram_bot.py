import os
import telebot

from dotenv import load_dotenv
from infrastructure.cbr_api import CBRApiRepository
from application.currency_service import CurrencyService


load_dotenv()

TOKEN = os.getenv("BOT_TOKEN")

if not TOKEN:
    raise ValueError("Не найден токен Telegram-бота в файле .env")

bot = telebot.TeleBot(TOKEN)

repository = CBRApiRepository()
currency_service = CurrencyService(repository)


@bot.message_handler(commands=["start"])
def start(message):
    bot.send_message(
        message.chat.id,
        "Я CurrencyBot — бот для работы с курсами валют.\n\n"
        "Узнать команды: /help"
    )


@bot.message_handler(commands=["help"])
def help_command(message):
    bot.send_message(
        message.chat.id,
        "Доступные команды:\n\n"
        "/start — запуск бота\n"
        "/help — список команд\n"
        "/rates — актуальные курсы валют\n"
        "/convert [кол-во] [тип из] [тип в] — конвертация валют\n\n"
    )


@bot.message_handler(commands=["rates"])
def rates(message):
    try:
        currencies = currency_service.get_main_rates()

        response = "Актуальные курсы валют:\n\n"

        for currency in currencies:
            response += (
                f"{currency.code}: "
                f"{currency.rate:.2f} руб.\n"
            )

        bot.send_message(message.chat.id, response)

    except Exception:
        bot.send_message(
            message.chat.id,
            "Не удалось получить курсы валют. Попробуй позже."
        )


@bot.message_handler(commands=["convert"])
def convert(message):
    try:
        parts = message.text.split()

        if len(parts) != 4:
            raise ValueError(
                "Неверный формат команды"
            )

        amount = float(parts[1].replace(",", "."))
        from_code = parts[2]
        to_code = parts[3]

        result = currency_service.convert(
            amount,
            from_code,
            to_code
        )

        bot.send_message(
            message.chat.id,
            f"{amount:g} {from_code.upper()} = "
            f"{result:.2f} {to_code.upper()}"
        )

    except ValueError as error:
        bot.send_message(
            message.chat.id,
            "Не удалось выполнить конвертацию.\n\n"
            "Проверь сумму и коды валют.\n"
            "Пример: /convert 100 USD EUR"
        )

    except Exception:
        bot.send_message(
            message.chat.id,
            "Не удалось получить данные. Попробуй позже."
        )


def start_bot():
    bot.set_my_commands([
        telebot.types.BotCommand("start", "Запустить бота"),
        telebot.types.BotCommand("help", "Помощь"),
        telebot.types.BotCommand("rates", "Курсы валют"),
        telebot.types.BotCommand("convert", "Конвертация валют")
    ])

    print("CurrencyBot запущен!")

    bot.infinity_polling(skip_pending=True)