import json
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data"


class SettingsRepository:
    AVAILABLE_CURRENCIES = ["RUB", "USD", "EUR", "CNY"]

    def __init__(self):
        self.file_path = DATA_DIR / "user_settings.json"
        self.file_path.parent.mkdir(parents=True, exist_ok=True)

        if not self.file_path.exists():
            with open(self.file_path, "w", encoding="utf-8") as file:
                json.dump({}, file, ensure_ascii=False, indent=4)

    def get_default_currency(self, user_id):
        with open(self.file_path, "r", encoding="utf-8") as file:
            settings = json.load(file)

        return settings.get(str(user_id), "RUB")

    def set_default_currency(self, user_id, code):
        code = code.upper()

        if code not in self.AVAILABLE_CURRENCIES:
            raise ValueError("Неподдерживаемая валюта")

        with open(self.file_path, "r", encoding="utf-8") as file:
            settings = json.load(file)

        settings[str(user_id)] = code

        with open(self.file_path, "w", encoding="utf-8") as file:
            json.dump(settings, file, ensure_ascii=False, indent=4)