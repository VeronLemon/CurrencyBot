from pathlib import Path

import pandas as pd


PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = PROJECT_DIR / "data" / "analysis_data.csv"

CURRENCIES = ["USD", "EUR", "CNY"]


def analyze_data():
    if not DATA_FILE.exists():
        print("Файл с подготовленными данными не найден.")
        print("Сначала запустите prepare_data.py.")
        return

    data = pd.read_csv(DATA_FILE)

    if data.empty:
        print("Файл не содержит данных.")
        return

    for code in CURRENCIES:
        if code not in data.columns:
            print(f"В файле отсутствует столбец {code}.")
            return

    print("АНАЛИЗ КУРСОВ ВАЛЮТ")
    print("=" * 40)

    print(f"Количество записей: {len(data)}")
    print(f"Период: {data['date'].min()} — {data['date'].max()}")

    print("\nСТАТИСТИЧЕСКИЕ ПОКАЗАТЕЛИ")
    print("=" * 40)

    for code in CURRENCIES:
        rates = pd.to_numeric(data[code], errors="coerce").dropna()

        if rates.empty:
            print(f"\n{code}: недостаточно данных.")
            continue

        print(f"\nВалюта: {code}")
        print(f"Количество значений: {len(rates)}")
        print(f"Средний курс: {rates.mean():.4f}")
        print(f"Медиана: {rates.median():.4f}")
        print(f"Минимальный курс: {rates.min():.4f}")
        print(f"Максимальный курс: {rates.max():.4f}")
        print(f"Стандартное отклонение: {rates.std():.4f}")

        change = rates.iloc[-1] - rates.iloc[0]
        percent = change / rates.iloc[0] * 100

        print(f"Изменение за период: {change:+.4f}")
        print(f"Изменение в процентах: {percent:+.2f}%")

    print("\nКОРРЕЛЯЦИЯ МЕЖДУ ВАЛЮТАМИ")
    print("=" * 40)

    correlation = data[CURRENCIES].corr()

    print(correlation.round(3).to_string())

    print("\nАнализ завершён.")


if __name__ == "__main__":
    try:
        analyze_data()
    except Exception as error:
        print(f"Ошибка анализа данных: {error}")