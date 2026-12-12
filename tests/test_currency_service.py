from infrastructure.cbr_api import CBRApiRepository
from application.currency_service import CurrencyService

repository = CBRApiRepository()
service = CurrencyService(repository)

def test_get_main_rates():
    currencies = service.get_main_rates()

    assert len(currencies) == 3

    for currency in currencies:
        assert currency.rate > 0
        print(
            f"{currency.code}: "
            f"{currency.rate:.2f} руб."
        )

if __name__ == "__main__":
    try:
        test_get_main_rates()
        print("\nПроверка пройдена успешно!")


    except Exception as error:
        import traceback
        traceback.print_exc()