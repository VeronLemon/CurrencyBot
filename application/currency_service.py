class CurrencyService:
    MAIN_CURRENCIES = ["USD", "EUR", "CNY"]

    def __init__(self, repository):
        self.repository = repository

    def get_main_rates(self):
        currencies = self.repository.get_rates()

        return [
            currency for currency in currencies
            if currency.code in self.MAIN_CURRENCIES
        ]

    def get_currency(self, code):
        currencies = self.repository.get_rates()

        for currency in currencies:
            if currency.code == code.upper():
                return currency

        raise ValueError("Валюта не найдена")

    def convert(self, amount, from_code, to_code):
        if amount <= 0:
            raise ValueError("Сумма должна быть больше нуля")

        from_code = from_code.upper()
        to_code = to_code.upper()

        if from_code == "RUB":
            from_rate = 1
        else:
            from_rate = self.get_currency(from_code).rate

        if to_code == "RUB":
            to_rate = 1
        else:
            to_rate = self.get_currency(to_code).rate

        rubles = amount * from_rate
        result = rubles / to_rate

        return round(result, 2)

    def get_history(self, code, start_date, end_date):
        currency = self.get_currency(code)

        return self.repository.get_history(
            currency.currency_id,
            start_date,
            end_date
        )