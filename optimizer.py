"""Conservative inverse-volatility risk budgeting with exposure constraints."""
import numpy as np
import pandas as pd


def optimize_weights(signals: pd.DataFrame, returns: pd.DataFrame, *, lookback: int = 60,
                     max_position: float = 0.10, max_gross: float = 0.80) -> pd.DataFrame:
    """Scale signed strategy signals by inverse trailing volatility.

    This is a transparent risk-budgeting baseline, not a return-maximizing
    optimizer. Covariance is estimated from trailing data only.
    """
    weights = pd.DataFrame(0.0, index=signals.index, columns=signals.columns)
    for t in range(len(signals)):
        sig = signals.iloc[t].fillna(0.0)
        active = sig.abs() > 0
        if not active.any():
            continue
        start = max(0, t - lookback)
        hist = returns.iloc[start:t].reindex(columns=signals.columns)
        vol = hist.std(ddof=1).replace(0, np.nan)
        median_vol = vol.dropna().median() if vol.notna().any() else 1.0
        vol = vol.fillna(median_vol).replace(0, np.nan).fillna(1.0)
        raw = sig / vol
        denom = raw.abs().sum()
        if denom > 0:
            raw = raw / denom * min(max_gross, max_position * int(active.sum()))
        raw = raw.clip(-max_position, max_position)
        gross = raw.abs().sum()
        if gross > max_gross:
            raw *= max_gross / gross
        weights.iloc[t] = raw
    return weights
