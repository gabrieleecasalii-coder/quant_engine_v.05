"""Performance statistics for periodic portfolio returns."""
import numpy as np
import pandas as pd

TRADING_DAYS = 252


def performance_metrics(returns: pd.Series, equity: pd.Series, periods_per_year: int = TRADING_DAYS) -> dict[str, float]:
    r, e = returns.dropna().astype(float), equity.dropna().astype(float)
    keys = ("total_return", "cagr", "annual_volatility", "sharpe", "sortino", "max_drawdown", "calmar", "positive_periods", "observations")
    if r.empty or e.empty:
        return {k: float("nan") for k in keys}
    total = float(e.iloc[-1] / e.iloc[0] - 1)
    years = max(len(r) / periods_per_year, 1 / periods_per_year)
    cagr = float((e.iloc[-1] / e.iloc[0]) ** (1 / years) - 1) if e.iloc[-1] > 0 else -1.0
    vol = float(r.std(ddof=1) * np.sqrt(periods_per_year)) if len(r) > 1 else 0.0
    annual_mean = float(r.mean() * periods_per_year)
    sharpe = annual_mean / vol if vol > 0 else 0.0
    downside = r.clip(upper=0)
    downside_dev = float(np.sqrt((downside ** 2).mean()) * np.sqrt(periods_per_year))
    sortino = annual_mean / downside_dev if downside_dev > 0 else 0.0
    dd = e / e.cummax() - 1
    max_dd = float(dd.min())
    return {"total_return": total, "cagr": cagr, "annual_volatility": vol,
            "sharpe": float(sharpe), "sortino": float(sortino), "max_drawdown": max_dd,
            "calmar": float(cagr / abs(max_dd)) if max_dd < 0 else 0.0,
            "positive_periods": float((r > 0).mean()), "observations": float(len(r))}


def benchmark_metrics(strategy_returns: pd.Series, benchmark_returns: pd.Series) -> dict[str, float]:
    pair = pd.concat([strategy_returns.rename("strategy"), benchmark_returns.rename("benchmark")], axis=1).dropna()
    if len(pair) < 3 or pair.benchmark.var() <= 0:
        return {"correlation": float("nan"), "beta": float("nan"), "information_ratio": float("nan"), "active_return": float("nan")}
    active = pair.strategy - pair.benchmark
    beta = pair.strategy.cov(pair.benchmark) / pair.benchmark.var()
    te = active.std(ddof=1) * np.sqrt(TRADING_DAYS)
    return {"correlation": float(pair.strategy.corr(pair.benchmark)), "beta": float(beta),
            "information_ratio": float(active.mean() * TRADING_DAYS / te) if te > 0 else 0.0,
            "active_return": float((1 + pair.strategy).prod() - (1 + pair.benchmark).prod())}
