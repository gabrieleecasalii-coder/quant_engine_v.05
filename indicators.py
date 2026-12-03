import pandas as pd


def zscore(series: pd.Series, window: int = 20) -> pd.Series:
    mean = series.rolling(window).mean()
    std = series.rolling(window).std(ddof=0).replace(0, float("nan"))
    return (series - mean) / std


def annualized_volatility(returns: pd.Series, window: int = 20) -> pd.Series:
    return returns.rolling(window).std(ddof=1) * (252 ** 0.5)
