from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt


PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = PROJECT_DIR / "data" / "analysis_data.csv"
CURRENCIES = ["USD", "EUR", "CNY"]


def build_plots():
    if not DATA_FILE.exists():
        print("Файл с данными не найден.")
        print("Сначала запустите prepare_data.py.")
        return

    data = pd.read_csv(DATA_FILE)

    if data.empty:
        print("Нет данных для построения графиков.")
        return

    for code in CURRENCIES:
        if code not in data.columns:
            print(f"В файле отсутствует столбец {code}.")
            return

    data["date"] = pd.to_datetime(data["date"])

    for code in CURRENCIES:
        data[code] = pd.to_numeric(data[code], errors="coerce")

    data = data.sort_values("date")

    fig, axes = plt.subplots(3, 1, figsize=(12, 12))

    for ax, code in zip(axes, CURRENCIES):
        currency_data = data.dropna(subset=[code])

        ax.plot(
            currency_data["date"],
            currency_data[code],
            label=code
        )

        ax.set_title(f"Изменение курса {code}")
        ax.set_xlabel("Дата")
        ax.set_ylabel("Курс к рублю")
        ax.grid(True)
        ax.legend()

    plt.tight_layout()

    dynamics_file = PROJECT_DIR / "data" / "currency_dynamics.png"
    plt.savefig(dynamics_file, dpi=300)

    plt.show()

    correlation = data[CURRENCIES].corr()

    fig, ax = plt.subplots(figsize=(7, 6))

    image = ax.imshow(correlation, cmap="coolwarm", vmin=-1, vmax=1)

    ax.set_xticks(range(len(CURRENCIES)))
    ax.set_yticks(range(len(CURRENCIES)))

    ax.set_xticklabels(CURRENCIES)
    ax.set_yticklabels(CURRENCIES)

    for i in range(len(CURRENCIES)):
        for j in range(len(CURRENCIES)):
            ax.text(
                j,
                i,
                f"{correlation.iloc[i, j]:.3f}",
                ha="center",
                va="center"
            )

    ax.set_title("Корреляция между валютами")

    fig.colorbar(image, ax=ax)

    plt.tight_layout()

    correlation_file = PROJECT_DIR / "data" / "currency_correlation.png"
    plt.savefig(correlation_file, dpi=300)

    plt.show()

    print("Графики успешно построены.")
    print(f"График курсов: {dynamics_file}")
    print(f"График корреляции: {correlation_file}")


if __name__ == "__main__":
    try:
        build_plots()
    except Exception as error:
        print(f"Ошибка построения графиков: {error}")