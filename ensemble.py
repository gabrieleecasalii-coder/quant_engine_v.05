"""Combine the original three strategies with optional pairs signals."""
import pandas as pd
import numpy as np
from strategies.momentum import MomentumStrategy
from strategies.mean_reversion import MeanReversionStrategy
from strategies.volatility import VolatilityBreakoutStrategy
from research.pairs import pairs_signals


class Ensemble:
    def __init__(self, include_pairs: bool = True):
        self.strategies = [MomentumStrategy(), MeanReversionStrategy(), VolatilityBreakoutStrategy()]
        self.include_pairs = include_pairs

    def signals(self, data: dict[str, pd.DataFrame]) -> pd.DataFrame:
        symbols = sorted(data)
        close = pd.concat({s: data[s]["close"] for s in symbols}, axis=1).dropna(how="any")
        votes = pd.DataFrame(index=close.index, columns=symbols, dtype=float)
        for symbol in symbols:
            frame = data[symbol].reindex(close.index)
            individual = pd.concat([strategy.signal(frame).rename(strategy.name) for strategy in self.strategies], axis=1)
            score = individual.mean(axis=1)
            votes[symbol] = pd.Series(0.0, index=close.index).mask(score >= 1/3, 1.0).mask(score <= -1/3, -1.0)
        if self.include_pairs and len(symbols) > 1:
            pair = pairs_signals(close)
            # Pairs votes are one additional independent vote, not a standalone override.
            votes = ((votes * len(self.strategies) + pair) / (len(self.strategies) + 1)).apply(
                lambda col: col.where(col.abs() < 0.25, np.sign(col))
            )
        return votes.fillna(0.0)

    def signal(self, frame: pd.DataFrame) -> pd.Series:
        individual = pd.concat([s.signal(frame).rename(s.name) for s in self.strategies], axis=1)
        score = individual.mean(axis=1)
        return pd.Series(0, index=frame.index).mask(score >= 1/3, 1).mask(score <= -1/3, -1)
