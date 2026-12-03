"""Synthetic demo data and validated CSV history loader."""
from pathlib import Path
import numpy as np
import pandas as pd
from config import ASSETS, SETTINGS

REQUIRED = {"open", "high", "low", "close", "volume"}


def load_demo_data() -> dict[str, pd.DataFrame]:
    rng = np.random.default_rng(SETTINGS.random_seed)
    dates = pd.bdate_range(end=pd.Timestamp.today().normalize(), periods=SETTINGS.demo_bars)
    result = {}
    for i, symbol in enumerate(ASSETS):
        base = 100 + i * 35
        drift = 0.00015 + i * 0.000015
        vol = 0.009 + i * 0.0015
        returns = rng.normal(drift, vol, len(dates))
        close = base * np.exp(np.cumsum(returns))
        overnight = rng.normal(0, vol / 4, len(dates))
        open_ = close * (1 + overnight)
        high = np.maximum(open_, close) * (1 + rng.uniform(0, vol / 2, len(dates)))
        low = np.minimum(open_, close) * (1 - rng.uniform(0, vol / 2, len(dates)))
        volume = rng.integers(500_000, 5_000_000, len(dates))
        result[symbol] = pd.DataFrame(
            {"open": open_, "high": high, "low": low, "close": close, "volume": volume}, index=dates
        )
    return result


def load_csv_directory(directory: str | Path) -> dict[str, pd.DataFrame]:
    """Load one <SYMBOL>.csv per asset. Requires date, open, high, low, close, volume."""
    root = Path(directory)
    if not root.exists() or not root.is_dir():
        raise FileNotFoundError(f"History directory not found: {root}")
    result: dict[str, pd.DataFrame] = {}
    for path in sorted(root.glob("*.csv")):
        frame = pd.read_csv(path)
        frame.columns = [str(c).strip().lower() for c in frame.columns]
        if "date" not in frame.columns:
            raise ValueError(f"{path.name}: missing 'date' column")
        missing = REQUIRED - set(frame.columns)
        if missing:
            raise ValueError(f"{path.name}: missing columns {sorted(missing)}")
        frame["date"] = pd.to_datetime(frame["date"], errors="coerce", utc=True).dt.tz_convert(None)
        frame = frame.dropna(subset=["date"]).set_index("date").sort_index()
        frame = frame[sorted(REQUIRED)].apply(pd.to_numeric, errors="coerce")
        frame = frame.dropna(subset=["open", "high", "low", "close"])
        frame = frame[~frame.index.duplicated(keep="last")]
        if frame.empty or (frame[["open", "high", "low", "close"]] <= 0).any().any():
            raise ValueError(f"{path.name}: no valid positive OHLC observations")
        result[path.stem.upper()] = frame
    if not result:
        raise FileNotFoundError(f"No CSV files found in {root}")
    return result
