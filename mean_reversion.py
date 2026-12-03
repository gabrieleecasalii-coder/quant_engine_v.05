import pandas as pd
from strategies.base import Strategy
from research.indicators import zscore

class MeanReversionStrategy(Strategy):
    name = "mean_reversion"
    def signal(self, frame: pd.DataFrame) -> pd.Series:
        z = zscore(frame.close, 30)
        return pd.Series(0, index=frame.index).mask(z < -1.5, 1).mask(z > 1.5, -1)
