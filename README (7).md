# QUANT ENGINE v0.5.0

Multi-asset quantitative research terminal with historical-data backtesting, experimental pairs signals, risk-budgeted portfolio sizing, benchmark diagnostics, run logging, and a Streamlit web interface.

**Safety boundary:** simulation/research only. There is no live brokerage integration, no real order routing, and no claim that any strategy is profitable. Do not upload API keys or brokerage credentials.

## Included from the earlier milestones

- v0.1 foundations: Python project, synthetic demo universe, strategy abstractions, ensemble signals, paper broker module, risk controls, and terminal CLI.
- v0.2/v0.3 research foundations: historical CSV ingestion, signal lag, turnover-based commission/slippage estimates, equity curve, target weights, performance metrics, CSV exports, and unit tests.
- v0.4 additions: experimental rolling pairs/statistical-arbitrage signals, inverse-volatility risk budgeting, and benchmark-relative diagnostics.
- v0.5 additions: browser-based Streamlit terminal, run-history SQLite log, downloadable weights, Docker packaging, and deployment configuration.

## Local setup (Windows PowerShell)

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
streamlit run app.py
```

Open the local URL printed by Streamlit, normally `http://localhost:8501`.

The original terminal interface is retained and updated to v0.5:

```powershell
python main.py
```

## Historical data

Upload one CSV per asset in the web interface, or place files in `data/history/` for the CLI. Required columns:

```csv
date,open,high,low,close,volume
2024-01-02,472.00,475.00,470.00,474.00,50000000
```

Use consistent adjusted/unadjusted price conventions, document each data source, and check its licence/terms. The web app currently accepts historical CSV uploads; it does not fetch live market prices. If no data is uploaded in the UI, the demo uses reproducible synthetic data and labels it as synthetic.

## Hosting

### Streamlit Community Cloud (simple route)

1. Create a GitHub repository and upload the contents of this project (the repository root must contain `app.py` and `requirements.txt`).
2. Sign in to Streamlit Community Cloud with the GitHub account.
3. Create an app, select the repository, branch, and `app.py` as the entry point.
4. Deploy. Streamlit will provide the hosted URL.

### Docker / Render-compatible

The repository includes a `Dockerfile`, `Procfile`, and `render.yaml`. A Docker host can run the app on port 8501 (or the platform-provided `$PORT` for the Procfile route).

**Persistence note:** the included SQLite run history is local to the app filesystem. Free hosted environments may reset or discard local files when restarting/redeploying. For durable multi-user hosted use, add a managed PostgreSQL database and authentication before relying on saved records. Do not expose private CSV datasets publicly.

## v0.5 research modules

- Momentum, mean-reversion, volatility-breakout strategies.
- Experimental rolling pairs signals selected using trailing correlations and spread z-scores.
- Inverse-volatility sizing with per-asset and gross-exposure caps.
- Lagged execution: signals are shifted before portfolio returns are applied.
- Estimated commission and slippage costs.
- Total return, CAGR, annualized volatility, Sharpe, Sortino, drawdown, Calmar, positive-period ratio.
- SPY benchmark comparison when SPY is included in the aligned dataset: correlation, beta, information ratio, and compounded-return comparison.
- Streamlit dashboard, portfolio weights, equity/drawdown charts, CSV export, SQLite run log.

## Important limitations

This is an educational research prototype, not an institutional-grade quant platform. Daily close-to-close backtests use simplified cost estimates. There is no bid/ask order book, market impact, partial-fill model, dividend/corporate-action processing, borrow/financing fee model, tax model, delisted-asset history, survivorship-bias correction, exchange calendar, live data feed, authentication, or multi-user permissions. Pairs trading is experimental and does not establish cointegration or market neutrality. The optimizer is a transparent inverse-volatility risk-budget baseline, not a return forecast or a globally optimal portfolio. Benchmark statistics are descriptive. Validate with clean data, out-of-sample and walk-forward tests, and stress tests before drawing conclusions.
