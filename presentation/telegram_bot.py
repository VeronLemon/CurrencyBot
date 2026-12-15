import os
from datetime import date, timedelta, datetime

import telebot
from telebot import types
from dotenv import load_dotenv

from infrastructure.cbr_api import CBRApiRepository
from infrastructure.settings_repository import SettingsRepository
from application.currency_service import CurrencyService


load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")

if not BOT_TOKEN:
    raise ValueError("Не найден токен Telegram-бота в файле .env")

bot = telebot.TeleBot(BOT_TOKEN)

currency_repository = CBRApiRepository()
currency_service = CurrencyService(currency_repository)
settings_repository = SettingsRepository()


@bot.message_handler(commands=["start"])
def start(message):
    bot.send_message(
        message.chat.id,
        "Я CurrencyBot — бот для работы с курсами валют.\n\n"
        "Узнать команды: /help"
    )


@bot.message_handler(commands=["help"])
def help_command(message):
    text = (
        "Доступные команды:\n\n"
        "/start — запуск бота\n"
        "/help — список команд\n"
        "/rates — курсы валют\n"
        "/convert — конвертация валют\n"
        "/history — история курса валют\n"
        "/settings — настройки пользователя\n\n"
    )

    bot.send_message(message.chat.id, text)


@bot.message_handler(commands=["settings"])
def settings(message):
    user_id = message.from_user.id
    current_currency = settings_repository.get_default_currency(user_id)

    keyboard = types.InlineKeyboardMarkup(row_width=2)

    buttons = [
        types.InlineKeyboardButton(
            "RUB",
            callback_data="settings_RUB"
        ),
        types.InlineKeyboardButton(
            "USD",
            callback_data="settings_USD"
        ),
        types.InlineKeyboardButton(
            "EUR",
            callback_data="settings_EUR"
        ),
        types.InlineKeyboardButton(
            "CNY",
            callback_data="settings_CNY"
        )
    ]

    keyboard.add(*buttons)

    bot.send_message(
        message.chat.id,
        f"Настройки пользователя\n\n"
        f"Текущая основная валюта: {current_currency}\n\n"
        f"Выберите валюту:",
        reply_markup=keyboard
    )


@bot.callback_query_handler(func=lambda call: call.data.startswith("settings_"))
def change_currency(call):
    user_id = call.from_user.id
    currency_code = call.data.split("_")[1]

    try:
        settings_repository.set_default_currency(
            user_id,
            currency_code
        )

        bot.answer_callback_query(
            call.id,
            "Настройки сохранены!"
        )

        bot.edit_message_text(
            f"Настройки пользователя\n\n"
            f"Основная валюта: {currency_code}\n\n"
            f"Новая валюта успешно сохранена.",
            call.message.chat.id,
            call.message.message_id
        )

    except Exception as error:
        bot.answer_callback_query(
            call.id,
            f"Ошибка: {error}",
            show_alert=True
        )

@bot.message_handler(commands=["rates"])
def rates(message):
    try:
        parts = message.text.split()

        if len(parts) > 2:
            bot.send_message(
                message.chat.id,
                "Формат команды: /rates [дата]\n"
                "Пример: /rates 15.12.2025"
            )
            return

        selected_date = None

        if len(parts) == 2:
            selected_date = datetime.strptime(
                parts[1],
                "%d.%m.%Y"
            ).date()

            if selected_date > date.today():
                bot.send_message(
                    message.chat.id,
                    "Нельзя выбрать будущую дату."
                )
                return

        user_id = message.from_user.id
        base_currency = settings_repository.get_default_currency(user_id)

        rates_data = currency_service.get_rates_in_base(
            base_currency,
            selected_date
        )

        date_text = (
            selected_date.strftime("%d.%m.%Y")
            if selected_date
            else date.today().strftime("%d.%m.%Y")
        )

        text = (
            f"Курсы валют на {date_text}\n"
            f"Относительно {base_currency}:\n\n"
        )

        for code, rate in rates_data:
            text += f"{code}: {rate:.4f} {base_currency}\n"

        bot.send_message(message.chat.id, text)

    except ValueError:
        bot.send_message(
            message.chat.id,
            "Неверный формат даты. Используй ДД.ММ.ГГГГ."
        )

    except Exception as error:
        bot.send_message(
            message.chat.id,
            f"Не удалось получить курсы валют: {error}"
        )


@bot.message_handler(commands=["convert"])
def convert(message):
    try:
        parts = message.text.split()

        if len(parts) not in [3, 4]:
            bot.send_message(
                message.chat.id,
                "Формат команды:\n"
                "/convert [сумма исходная_валюта] [валюта_назначения]\n"
                "Примеры:\n"
                "/convert 100 USD EUR\n"
                "/convert 100 USD"
            )
            return

        amount = float(parts[1].replace(",", "."))
        from_code = parts[2].upper()

        if len(parts) == 4:
            to_code = parts[3].upper()
        else:
            to_code = settings_repository.get_default_currency(
                message.from_user.id
            )

        result = currency_service.convert(
            amount,
            from_code,
            to_code
        )

        bot.send_message(
            message.chat.id,
            f"{amount:g} {from_code} = {result:.2f} {to_code}"
        )

    except ValueError as error:
        bot.send_message(
            message.chat.id,
            f"Ошибка: {error}"
        )

    except Exception as error:
        bot.send_message(
            message.chat.id,
            f"Не удалось выполнить конвертацию: {error}"
        )


@bot.message_handler(commands=["history"])
def history(message):
    try:
        parts = message.text.split()

        if len(parts) not in [2, 3]:
            bot.send_message(
                message.chat.id,
                "Формат команды:\n"
                "/history USD [количество дней]\n\n"
                "Пример: /history EUR 7"
            )
            return

        code = parts[1].upper()
        days = int(parts[2]) if len(parts) == 3 else 30

        if days < 1 or days > 365:
            bot.send_message(
                message.chat.id,
                "Количество дней должно быть от 1 до 365."
            )
            return

        end_date = date.today()
        start_date = end_date - timedelta(days=days)

        history_data = currency_service.get_history(
            code,
            start_date,
            end_date
        )

        if not history_data:
            bot.send_message(
                message.chat.id,
                "История курса за выбранный период не найдена."
            )
            return

        text = f"История курса {code} за последние {days} дней:\n\n"

        for item in history_data:
            line = f"{item['date']}: {item['rate']:.4f} RUB\n"

            if len(text) + len(line) > 4000:
                bot.send_message(message.chat.id, text)
                text = ""

            text += line

        if text:
            bot.send_message(message.chat.id, text)

        bot.send_message(message.chat.id, "Конец истории.")

    except ValueError as error:
        bot.send_message(
            message.chat.id,
            f"Ошибка: {error}"
        )

    except Exception as error:
        bot.send_message(
            message.chat.id,
            f"Не удалось получить историю курса: {error}"
        )


def start_bot():
    bot.set_my_commands([
        types.BotCommand("start", "Запуск бота"),
        types.BotCommand("help", "Список команд"),
        types.BotCommand("rates", "Курсы валют"),
        types.BotCommand("convert", "Конвертация валют"),
        types.BotCommand("history", "История курса"),
        types.BotCommand("settings", "Настройки пользователя")
    ])

    print("CurrencyBot запущен.")

    bot.infinity_polling(skip_pending=True)