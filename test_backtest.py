import unittest
import numpy as np
import pandas as pd
from backtesting.engine import BacktestEngine
from backtesting.metrics import performance_metrics

class AlwaysLong:
    def signal(self, frame):
        return pd.Series(1, index=frame.index)

class BacktestTests(unittest.TestCase):
    def setUp(self):
        idx = pd.bdate_range("2024-01-01", periods=100)
        close = pd.Series(100 * (1.001 ** np.arange(100)), index=idx)
        self.data = {"TEST": pd.DataFrame({"open": close, "high": close, "low": close,
                                            "close": close, "volume": 1000}, index=idx)}

    def test_signal_is_lagged(self):
        result = BacktestEngine(commission_bps=0, slippage_bps=0).run(self.data, AlwaysLong())
        self.assertEqual(float(result.weights.iloc[0, 0]), 0.0)
        self.assertAlmostEqual(float(result.weights.iloc[1, 0]), 0.10)

    def test_costs_nonnegative(self):
        result = BacktestEngine().run(self.data, AlwaysLong())
        self.assertTrue((result.costs >= 0).all())

    def test_metrics_keys(self):
        result = BacktestEngine().run(self.data, AlwaysLong())
        for key in ("total_return", "cagr", "sharpe", "sortino", "max_drawdown", "calmar"):
            self.assertIn(key, result.metrics)

if __name__ == "__main__":
    unittest.main()
