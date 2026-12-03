"""QUANT ENGINE v0.5 — multi-asset research backtester; paper-only."""
from pathlib import Path
import pandas as pd
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich import box

from config import SETTINGS
from data.market_data import load_demo_data, load_csv_directory
from strategies.ensemble import Ensemble
from backtesting.engine import BacktestEngine

console = Console()


def fmt_pct(value: float) -> str:
    return f"{value:.2%}" if pd.notna(value) else "n/a"


def run():
    history_dir = Path("data/history")
    csv_files = list(history_dir.glob("*.csv")) if history_dir.exists() else []
    if csv_files:
        data = load_csv_directory(history_dir)
        source = f"CSV history ({len(data)} assets)"
    else:
        data = load_demo_data()
        source = "SYNTHETIC DEMO DATA — NOT MARKET HISTORY"

    result = BacktestEngine().run(data, Ensemble())
    Path("results").mkdir(exist_ok=True)
    report = pd.DataFrame({"equity": result.equity, "returns": result.returns,
                           "turnover": result.turnover, "estimated_costs": result.costs})
    report.to_csv("results/backtest_timeseries.csv", index_label="date")
    result.weights.to_csv("results/target_weights.csv", index_label="date")

    console.print(Panel.fit(
        "[bold white]QUANT ENGINE v0.5[/bold white]\n[green]RESEARCH / BACKTEST MODE — NO LIVE ORDERS[/green]\n"
        f"[dim]Data source: {source}[/dim]", border_style="bright_blue"))

    metrics = result.metrics
    table = Table(title="Portfolio performance", box=box.SIMPLE_HEAVY)
    table.add_column("Metric")
    table.add_column("Result", justify="right")
    rows = [
        ("Starting capital", f"${SETTINGS.starting_cash:,.2f}"),
        ("Ending equity", f"${result.equity.iloc[-1]:,.2f}"),
        ("Total return", fmt_pct(metrics["total_return"])),
        ("CAGR (annualized)", fmt_pct(metrics["cagr"])),
        ("Annualized volatility", fmt_pct(metrics["annual_volatility"])),
        ("Sharpe ratio", f"{metrics['sharpe']:.2f}"),
        ("Sortino ratio", f"{metrics['sortino']:.2f}"),
        ("Maximum drawdown", fmt_pct(metrics["max_drawdown"])),
        ("Calmar ratio", f"{metrics['calmar']:.2f}"),
        ("Positive periods", fmt_pct(metrics["positive_periods"])),
        ("Observations", f"{int(metrics['observations']):,}"),
    ]
    for a, b in rows:
        table.add_row(a, b)
    console.print(table)

    assets = Table(title="Latest target weights", box=box.SIMPLE)
    assets.add_column("Asset")
    assets.add_column("Weight", justify="right")
    for symbol, weight in result.weights.iloc[-1].items():
        assets.add_row(symbol, f"{weight:+.2%}")
    console.print(assets)
    console.print("[dim]Reports saved to results/backtest_timeseries.csv and results/target_weights.csv[/dim]")
    if not csv_files:
        console.print("[yellow]For meaningful research, add properly sourced historical CSV files to data/history. Synthetic results are only a software check.[/yellow]")

if __name__ == "__main__":
    run()
