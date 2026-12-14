import csv
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data"


class DatasetRepository:
    def __init__(self):
        self.file_path = DATA_DIR / "currency_rates.csv"
        self.file_path.parent.mkdir(parents=True, exist_ok=True)

        if not self.file_path.exists():
            with open(
                self.file_path,
                "w",
                newline="",
                encoding="utf-8"
            ) as file:
                writer = csv.writer(file)
                writer.writerow(["date", "code", "rate"])

    def save_history(self, code, history):
        existing_records = set()

        with open(
            self.file_path,
            "r",
            newline="",
            encoding="utf-8"
        ) as file:
            reader = csv.DictReader(file)

            for row in reader:
                existing_records.add(
                    (row["date"], row["code"])
                )

        with open(
            self.file_path,
            "a",
            newline="",
            encoding="utf-8"
        ) as file:
            writer = csv.writer(file)

            for item in history:
                date = item["date"].isoformat()

                if (date, code) not in existing_records:
                    writer.writerow([
                        date,
                        code,
                        item["rate"]
                    ])
                    existing_records.add((date, code))

    def get_all(self):
        with open(
            self.file_path,
            "r",
            newline="",
            encoding="utf-8"
        ) as file:
            reader = csv.DictReader(file)
            return list(reader)