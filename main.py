from presentation.telegram_bot import start_bot

if __name__ == "__main__":
    try:
        start_bot()
    except KeyboardInterrupt:
        print("\nCurrencyBot остановлен.")
    except Exception as error:
        print(f"Ошибка запуска бота: {error}")