"""Close-to-close portfolio backtester with lagged signals and realistic cost estimates."""
from dataclasses import dataclass
import pandas as pd
from config import SETTINGS
from backtesting.metrics import performance_metrics
from portfolio.optimizer import optimize_weights


@dataclass
class BacktestResult:
    equity: pd.Series
    returns: pd.Series
    weights: pd.DataFrame
    turnover: pd.Series
    costs: pd.Series
    metrics: dict[str, float]
    benchmark_returns: pd.Series | None = None
    benchmark_equity: pd.Series | None = None


class BacktestEngine:
    def __init__(self, starting_cash=None, commission_bps=None, slippage_bps=None,
                 max_position_weight=None, max_gross_exposure=None):
        self.starting_cash = starting_cash if starting_cash is not None else SETTINGS.starting_cash
        commission = commission_bps if commission_bps is not None else SETTINGS.commission_bps
        slippage = slippage_bps if slippage_bps is not None else SETTINGS.slippage_bps
        self.cost_rate = (commission + slippage) / 10_000
        self.max_position_weight = max_position_weight if max_position_weight is not None else SETTINGS.max_position_weight
        self.max_gross_exposure = max_gross_exposure if max_gross_exposure is not None else SETTINGS.max_gross_exposure

    def run(self, data: dict[str, pd.DataFrame], ensemble, benchmark: str | None = "SPY") -> BacktestResult:
        if not data:
            raise ValueError("No market data supplied")
        symbols = sorted(data)
        close = pd.concat({s: data[s]["close"].astype(float) for s in symbols}, axis=1).dropna(how="any")
        if len(close) < 65:
            raise ValueError("At least 65 aligned observations are required for the rolling strategies")
        if (close <= 0).any().any():
            raise ValueError("Close prices must be positive")
        returns = close.pct_change().replace([float("inf"), -float("inf")], 0).fillna(0)
        if hasattr(ensemble, "signals"):
            raw = ensemble.signals(data).reindex(index=close.index, columns=symbols).fillna(0).clip(-1, 1)
        else:
            raw = pd.DataFrame({s: ensemble.signal(data[s].reindex(close.index)) for s in symbols}, index=close.index)
        # Risk-budget optimizer sees only observations strictly before t.
        target = optimize_weights(raw, returns, max_position=self.max_position_weight,
                                  max_gross=self.max_gross_exposure)
        # A signal observed after close[t] becomes a position from t+1.
        weights = target.shift(1).fillna(0.0)
        turnover = weights.diff().abs().sum(axis=1).fillna(weights.iloc[0].abs().sum())
        costs = turnover * self.cost_rate
        gross_returns = (weights * returns).sum(axis=1)
        net_returns = (gross_returns - costs).clip(lower=-0.99)
        equity = self.starting_cash * (1 + net_returns).cumprod()
        metrics = performance_metrics(net_returns, equity)
        bench_returns = bench_equity = None
        if benchmark and benchmark in returns.columns:
            bench_returns = returns[benchmark].rename(benchmark)
            bench_equity = self.starting_cash * (1 + bench_returns).cumprod()
        return BacktestResult(equity, net_returns, weights, turnover, costs, metrics, bench_returns, bench_equity)
