import pandas as pd
from strategies.base import Strategy

class MomentumStrategy(Strategy):
    name = "momentum"
    def signal(self, frame: pd.DataFrame) -> pd.Series:
        fast = frame.close.rolling(20).mean()
        slow = frame.close.rolling(60).mean()
        return pd.Series(0, index=frame.index).mask(fast > slow, 1).mask(fast < slow, -1)
