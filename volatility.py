import pandas as pd
from strategies.base import Strategy

class VolatilityBreakoutStrategy(Strategy):
    name = "volatility_breakout"
    def signal(self, frame: pd.DataFrame) -> pd.Series:
        prior_high = frame.high.shift(1).rolling(20).max()
        prior_low = frame.low.shift(1).rolling(20).min()
        return pd.Series(0, index=frame.index).mask(frame.close > prior_high, 1).mask(frame.close < prior_low, -1)
