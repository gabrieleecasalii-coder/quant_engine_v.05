"""Simple long/short paper broker. No live broker connection exists."""
from dataclasses import dataclass
from config import SETTINGS

@dataclass
class Fill:
    symbol: str
    units: float
    price: float
    fee: float

class PaperBroker:
    def __init__(self):
        self.cash = SETTINGS.starting_cash
        self.positions: dict[str, float] = {}
        self.fills: list[Fill] = []

    def rebalance(self, symbol: str, target_weight: float, price: float, equity: float) -> Fill | None:
        current_units = self.positions.get(symbol, 0.0)
        target_units = (equity * target_weight) / price
        delta = target_units - current_units
        if abs(delta * price) < 1e-8:
            return None
        direction = 1 if delta > 0 else -1
        fill_price = price * (1 + direction * SETTINGS.slippage_bps / 10_000)
        notional = abs(delta * fill_price)
        fee = notional * SETTINGS.commission_bps / 10_000
        self.cash -= delta * fill_price + fee
        self.positions[symbol] = target_units
        fill = Fill(symbol, delta, fill_price, fee)
        self.fills.append(fill)
        return fill

    def equity(self, prices: dict[str, float]) -> float:
        return self.cash + sum(units * prices[s] for s, units in self.positions.items() if s in prices)
