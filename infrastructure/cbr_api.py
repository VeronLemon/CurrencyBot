import requests
import xml.etree.ElementTree as ET

from datetime import datetime

from domain.currency import Currency

class CBRApiRepository:
    BASE_URL = "https://www.cbr.ru/scripts/"

    def get_rates(self, date=None):
        url = self.BASE_URL + "XML_daily.asp"

        params = {}

        if date:
            params["date_req"] = date.strftime("%d/%m/%Y")

        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()
        response.encoding = "windows-1251"

        root = ET.fromstring(response.text)

        currencies = []

        for item in root.findall("Valute"):
            code = item.findtext("CharCode")
            name = item.findtext("Name")
            nominal = int(item.findtext("Nominal"))
            value = float(item.findtext("Value").replace(",", "."))
            currency_id = item.attrib["ID"]

            currency = Currency(
                code=code,
                name=name,
                nominal=nominal,
                value=value,
                currency_id=currency_id
            )

            currencies.append(currency)

        return currencies

    def get_history(self, currency_id, start_date, end_date):
        url = self.BASE_URL + "XML_dynamic.asp"

        params = {
            "date_req1": start_date.strftime("%d/%m/%Y"),
            "date_req2": end_date.strftime("%d/%m/%Y"),
            "VAL_NM_RQ": currency_id
        }

        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()
        response.encoding = "windows-1251"

        root = ET.fromstring(response.text)

        history = []

        for item in root.findall("Record"):
            date = datetime.strptime(
                item.attrib["Date"], "%d.%m.%Y"
            ).date()

            nominal = int(item.findtext("Nominal"))
            value = float(item.findtext("Value").replace(",", "."))

            history.append({
                "date": date,
                "rate": value / nominal
            })

        return history