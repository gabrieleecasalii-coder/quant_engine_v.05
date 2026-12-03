import unittest
import numpy as np
import pandas as pd
from research.pairs import pairs_signals
from portfolio.optimizer import optimize_weights
from backtesting.metrics import benchmark_metrics

class V05Tests(unittest.TestCase):
    def test_pairs_signals_shape_and_values(self):
        idx = pd.bdate_range('2023-01-01', periods=150)
        base = np.exp(np.cumsum(np.random.default_rng(1).normal(0, .01, len(idx)))) * 100
        close = pd.DataFrame({'A': base, 'B': base * np.exp(np.random.default_rng(2).normal(0,.01,len(idx))), 'C': base[::-1]}, index=idx)
        signals = pairs_signals(close, lookback=30)
        self.assertEqual(signals.shape, close.shape)
        self.assertTrue(set(np.unique(signals.to_numpy())).issubset({-1.0, 0.0, 1.0}))

    def test_optimizer_respects_limits(self):
        idx = pd.bdate_range('2024-01-01', periods=100)
        returns = pd.DataFrame(np.random.default_rng(3).normal(0,.01,(100,4)), index=idx, columns=list('ABCD'))
        signals = pd.DataFrame(1.0, index=idx, columns=list('ABCD'))
        weights = optimize_weights(signals, returns, max_position=.10, max_gross=.30)
        self.assertLessEqual(float(weights.abs().max().max()), .1000001)
        self.assertLessEqual(float(weights.abs().sum(axis=1).max()), .3000001)

    def test_benchmark_metrics(self):
        idx = pd.bdate_range('2024-01-01', periods=100)
        b = pd.Series(np.random.default_rng(4).normal(0,.01,100), index=idx)
        s = b * .8
        m = benchmark_metrics(s, b)
        self.assertAlmostEqual(m['beta'], .8, places=1)
        self.assertIn('information_ratio', m)

if __name__ == '__main__':
    unittest.main()
