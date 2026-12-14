from datetime import date, timedelta

from infrastructure.cbr_api import CBRApiRepository
from infrastructure.dataset_repository import DatasetRepository


CURRENCIES = ["USD", "EUR", "CNY"]


def collect_data():
    api_repository = CBRApiRepository()
    dataset_repository = DatasetRepository()

    end_date = date.today()
    start_date = end_date - timedelta(days=365)

    print("Начинаем сбор истории валют...")
    print(f"Период: {start_date} — {end_date}\n")

    currencies = api_repository.get_rates()

    collected_count = 0

    for code in CURRENCIES:
        try:
            currency = next(
                (item for item in currencies if item.code == code),
                None
            )

            if currency is None:
                print(f"{code}: валюта не найдена.")
                continue

            print(f"Загружаем историю {code}...")

            history = api_repository.get_history(
                currency.currency_id,
                start_date,
                end_date
            )

            if not history:
                print(f"{code}: история не найдена.\n")
                continue

            dataset_repository.save_history(code, history)

            collected_count += len(history)

            print(f"{code}: получено записей — {len(history)}.")
            print("Данные сохранены.\n")

        except Exception as error:
            print(f"Ошибка загрузки {code}: {error}\n")

    print("Сбор данных завершён.")
    print(f"Всего получено записей: {collected_count}")
    print(f"Файл: {dataset_repository.file_path}")


if __name__ == "__main__":
    try:
        collect_data()
    except Exception as error:
        print(f"Не удалось выполнить сбор данных: {error}")