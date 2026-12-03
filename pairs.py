"""Rolling log-price pairs signals; research-only, not a market-neutral guarantee."""
import numpy as np
import pandas as pd


def pairs_signals(close: pd.DataFrame, lookback: int = 60, entry_z: float = 2.0, exit_z: float = 0.5) -> pd.DataFrame:
    """For each asset, pair it with its most correlated peer using past returns.

    Signals are +1/-1 on the two legs when the log-price spread is stretched.
    Pair selection uses trailing returns shifted one bar to avoid using the
    current bar to select the pair. Spread z-score itself is causal at t; the
    backtest engine shifts all signals before applying them.
    """
    out = pd.DataFrame(0.0, index=close.index, columns=close.columns)
    if close.shape[1] < 2 or len(close) < lookback + 2:
        return out
    logp = np.log(close.clip(lower=1e-12))
    returns = logp.diff()
    for i, symbol in enumerate(close.columns):
        corr = returns.shift(1).rolling(lookback).corr(returns.shift(1)[symbol])
        # At each date choose the highest absolute trailing correlation peer.
        for t in range(lookback + 1, len(close)):
            row = corr.iloc[t]
            row = row.drop(labels=[symbol], errors="ignore").dropna()
            if row.empty:
                continue
            peer = row.abs().idxmax()
            spread = logp[symbol] - logp[peer]
            window = spread.iloc[max(0, t - lookback + 1):t + 1]
            sd = window.std(ddof=1)
            if not np.isfinite(sd) or sd <= 1e-12:
                continue
            z = (spread.iloc[t] - window.mean()) / sd
            if z >= entry_z:
                out.iat[t, out.columns.get_loc(symbol)] = -1.0
                out.iat[t, out.columns.get_loc(peer)] = 1.0
            elif z <= -entry_z:
                out.iat[t, out.columns.get_loc(symbol)] = 1.0
                out.iat[t, out.columns.get_loc(peer)] = -1.0
            elif abs(z) <= exit_z:
                # Neutral exit; no persistent state is assumed in this simple signal model.
                pass
    return out
