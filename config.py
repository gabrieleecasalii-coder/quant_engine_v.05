"""Central configuration. This project is deliberately paper-trading only."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Settings:
    starting_cash: float = 100_000.0
    commission_bps: float = 2.0
    slippage_bps: float = 1.0
    max_position_weight: float = 0.10
    max_gross_exposure: float = 0.80
    max_drawdown_stop: float = 0.20
    demo_bars: int = 500
    random_seed: int = 7

SETTINGS = Settings()
ASSETS = ["SPY", "QQQ", "TLT", "GLD", "BTC-USD", "ETH-USD"]
