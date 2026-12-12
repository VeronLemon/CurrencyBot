from dataclasses import dataclass


@dataclass
class Currency:
    code: str
    name: str
    nominal: int
    value: float
    currency_id: str

    @property
    def rate(self):
        return self.value / self.nominal