from pathlib import Path

import pandas as pd


PROJECT_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = PROJECT_DIR / "data"

SOURCE_FILE = DATA_DIR / "currency_rates.csv"
RESULT_FILE = DATA_DIR / "analysis_data.csv"

CURRENCIES = ["USD", "EUR", "CNY"]


def prepare_data():
    if not SOURCE_FILE.exists():
        print("Файл с исходными данными не найден.")
        print("Сначала запустите collect_data.py.")
        return

    data = pd.read_csv(SOURCE_FILE)

    required_columns = ["date", "code", "rate"]

    if not all(column in data.columns for column in required_columns):
        print("В исходном файле отсутствуют необходимые столбцы.")
        return

    data = data.drop_duplicates(
        subset=["date", "code"],
        keep="last"
    )

    data["date"] = pd.to_datetime(data["date"], errors="coerce")
    data["rate"] = pd.to_numeric(data["rate"], errors="coerce")

    data = data.dropna(subset=["date", "rate"])
    data = data[data["rate"] > 0]
    data = data[data["code"].isin(CURRENCIES)]

    available_currencies = data["code"].unique()

    for code in CURRENCIES:
        if code not in available_currencies:
            print(f"Недостаточно данных для валюты {code}.")
            return

    result = data.pivot_table(
        index="date",
        columns="code",
        values="rate",
        aggfunc="last"
    )

    result = result.reindex(columns=CURRENCIES)
    result = result.sort_index()
    result = result.reset_index()

    result["date"] = result["date"].dt.strftime("%Y-%m-%d")

    result.to_csv(
        RESULT_FILE,
        index=False,
        encoding="utf-8-sig"
    )

    print("Подготовка данных завершена.")
    print(f"Количество записей: {len(result)}")
    print(f"Файл сохранён: {RESULT_FILE}")


if __name__ == "__main__":
    try:
        prepare_data()
    except Exception as error:
        print(f"Ошибка подготовки данных: {error}")