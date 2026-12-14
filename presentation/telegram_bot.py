import os
import telebot

from datetime import date, timedelta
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
        "Чтобы узнать доступные команды, отправь /help"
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
        "/history [тип] [кол-во дней] — история курсов валют\n\n"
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
            raise ValueError("Неверный формат команды")

        amount = float(parts[1].replace(",", "."))
        from_code = parts[2].upper()
        to_code = parts[3].upper()

        result = currency_service.convert(
            amount,
            from_code,
            to_code
        )

        bot.send_message(
            message.chat.id,
            f"{amount:g} {from_code} = "
            f"{result:.2f} {to_code}"
        )

    except ValueError:
        bot.send_message(
            message.chat.id,
            "Неверный формат команды.\n"
            "Пример: /convert 100 USD EUR"
        )

    except Exception:
        bot.send_message(
            message.chat.id,
            "Не удалось получить данные. Попробуй позже."
        )



@bot.message_handler(commands=["history"])
def history(message):
    try:
        parts = message.text.split()

        if len(parts) not in (2, 3):
            bot.send_message(
                message.chat.id,
                "Неверный формат команды.\n"
                "Пример: /history USD 30"
            )
            return

        code = parts[1].upper()
        days = int(parts[2]) if len(parts) == 3 else 30

        if days < 1 or days > 365:
            bot.send_message(
                message.chat.id,
                "Можно выбрать период от 1 до 365 дней."
            )
            return

        start_date = date.today() - timedelta(days=days)
        end_date = date.today()

        history_data = currency_service.get_history(
            code,
            start_date,
            end_date
        )

        if not history_data:
            bot.send_message(
                message.chat.id,
                "История для этой валюты не найдена."
            )
            return


        lines = [
            f"История курса {code} за последние {days} дней:",
            f"Найдено записей: {len(history_data)}",
            ""
        ]

        for item in history_data:
            lines.append(
                f"{item['date'].strftime('%d.%m.%Y')} — "
                f"{item['rate']:.2f} руб."
            )

        current_message = ""

        for line in lines:
            if len(current_message) + len(line) + 1 > 4000:
                if current_message:
                    bot.send_message(message.chat.id, current_message)

                current_message = line
            else:
                if current_message:
                    current_message += "\n"

                current_message += line

        if current_message:
            bot.send_message(message.chat.id, current_message)

    except ValueError:
        bot.send_message(
            message.chat.id,
            "Проверь формат команды и количество дней.\n"
            "Пример: /history USD 30"
        )

    except Exception as error:
        print(f"Ошибка получения истории: {error}")

        bot.send_message(
            message.chat.id,
            "Не удалось получить историю курсов. "
            "Попробуй позже."
        )


def start_bot():
    bot.set_my_commands([
        telebot.types.BotCommand("start", "Запустить бота"),
        telebot.types.BotCommand("help", "Помощь"),
        telebot.types.BotCommand("rates", "Курсы валют"),
        telebot.types.BotCommand("convert", "Конвертация валют"),
        telebot.types.BotCommand("history", "История курсов")
    ])

    print("CurrencyBot запущен!")

    bot.infinity_polling(skip_pending=True)