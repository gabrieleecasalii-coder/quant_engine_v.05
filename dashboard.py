from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich import box

console = Console()

def show_dashboard(equity: float, cash: float, positions: dict, fills: list, initial: float):
    console.clear()
    console.print(Panel.fit("[bold white]QUANT ENGINE[/bold white]  [dim]MULTI-ASSET QUANTITATIVE PAPER SYSTEM[/dim]\n[green]PAPER MODE — NO LIVE ORDERS[/green]", border_style="bright_blue"))
    pnl = equity - initial
    console.print(f"Equity: [bold]${equity:,.2f}[/bold]    Cash: ${cash:,.2f}    P&L: [{'green' if pnl >= 0 else 'red'}]${pnl:,.2f}[/] ({pnl/initial*100:+.2f}%)")
    table = Table(title="Open positions", box=box.SIMPLE_HEAVY)
    table.add_column("Asset"); table.add_column("Units", justify="right")
    for symbol, units in positions.items():
        table.add_row(symbol, f"{units:,.5f}")
    console.print(table)
    recent = Table(title="Recent simulated fills", box=box.SIMPLE)
    recent.add_column("Asset"); recent.add_column("Units", justify="right"); recent.add_column("Fill price", justify="right"); recent.add_column("Fee", justify="right")
    for fill in fills[-8:]:
        recent.add_row(fill.symbol, f"{fill.units:+.5f}", f"${fill.price:,.2f}", f"${fill.fee:.2f}")
    console.print(recent)
