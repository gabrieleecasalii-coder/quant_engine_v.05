"""QUANT ENGINE v0.5 web terminal. Simulation and research only."""
from __future__ import annotations
import io
import os
import hmac
import sqlite3
from pathlib import Path
from datetime import datetime, timezone

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from config import SETTINGS
from data.market_data import load_demo_data
from strategies.ensemble import Ensemble
from backtesting.engine import BacktestEngine
from backtesting.metrics import benchmark_metrics

ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / "results" / "quant_engine.sqlite3"
REQUIRED = {"open", "high", "low", "close", "volume"}

st.set_page_config(page_title="QUANT ENGINE | Research Terminal", page_icon="📈", layout="wide")


def access_gate():
    """Optional single-password gate for a personal hosted instance."""
    expected = os.getenv("QUANT_APP_PASSWORD", "")
    try:
        expected = expected or str(st.secrets.get("QUANT_APP_PASSWORD", ""))
    except Exception:
        pass
    if not expected:
        return
    if st.session_state.get("authenticated"):
        return
    st.title("QUANT ENGINE · Private access")
    supplied = st.text_input("Access password", type="password")
    if st.button("Unlock terminal", type="primary"):
        if hmac.compare_digest(supplied, expected):
            st.session_state.authenticated = True
            st.rerun()
        else:
            st.error("Incorrect password")
    st.stop()


access_gate()
st.markdown("""
<style>
.block-container {padding-top: 1.4rem; max-width: 1500px;}
[data-testid="stMetric"] {background: #101923; border: 1px solid #263746; padding: 14px 16px; border-radius: 8px;}
[data-testid="stSidebar"] {background: #0c131b;}
.small-muted {color:#8da0b3; font-size:0.82rem; letter-spacing:.08em;}
</style>
""", unsafe_allow_html=True)


def init_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as con:
        con.execute("CREATE TABLE IF NOT EXISTS runs (id INTEGER PRIMARY KEY, created_at TEXT, data_source TEXT, assets INTEGER, bars INTEGER, total_return REAL, sharpe REAL, max_drawdown REAL)")


def log_run(source, result, assets, bars):
    with sqlite3.connect(DB_PATH) as con:
        con.execute("INSERT INTO runs(created_at,data_source,assets,bars,total_return,sharpe,max_drawdown) VALUES(?,?,?,?,?,?,?)",
                    (datetime.now(timezone.utc).isoformat(), source, assets, bars,
                     result.metrics.get("total_return"), result.metrics.get("sharpe"), result.metrics.get("max_drawdown")))


def uploaded_data(files):
    data = {}
    for file in files:
        frame = pd.read_csv(file)
        frame.columns = [str(c).strip().lower() for c in frame.columns]
        if "date" not in frame or not REQUIRED.issubset(frame.columns):
            raise ValueError(f"{file.name}: richieste colonne date, open, high, low, close, volume")
        frame["date"] = pd.to_datetime(frame["date"], errors="coerce", utc=True).dt.tz_convert(None)
        frame = frame.dropna(subset=["date"]).set_index("date").sort_index()
        frame = frame[list(REQUIRED)].apply(pd.to_numeric, errors="coerce").dropna(subset=["open", "high", "low", "close"])
        frame = frame[~frame.index.duplicated(keep="last")]
        if frame.empty or (frame[["open", "high", "low", "close"]] <= 0).any().any():
            raise ValueError(f"{file.name}: prezzi OHLC non validi")
        data[Path(file.name).stem.upper()] = frame
    if not data:
        raise ValueError("Nessun CSV valido caricato")
    return data


init_db()
with st.sidebar:
    st.markdown("# QUANT ENGINE")
    st.markdown('<div class="small-muted">QUANTITATIVE RESEARCH TERMINAL · v0.5.0</div>', unsafe_allow_html=True)
    st.divider()
    st.subheader("Market data")
    source_choice = st.radio("Data source", ["Synthetic demo", "Upload historical CSV"], index=0)
    uploads = st.file_uploader("Upload one CSV per asset", type=["csv"], accept_multiple_files=True) if source_choice == "Upload historical CSV" else []
    st.caption("CSV columns: date, open, high, low, close, volume")
    st.divider()
    st.subheader("Research settings")
    starting_cash = st.number_input("Initial virtual capital ($)", min_value=1000, max_value=10_000_000, value=100_000, step=5000)
    max_position = st.slider("Maximum asset weight", 0.01, 0.30, 0.10, 0.01)
    max_gross = st.slider("Maximum gross exposure", 0.10, 1.50, 0.80, 0.05)
    commission = st.number_input("Commission (bps)", min_value=0.0, max_value=100.0, value=2.0, step=0.5)
    slippage = st.number_input("Slippage estimate (bps)", min_value=0.0, max_value=100.0, value=1.0, step=0.5)
    include_pairs = st.toggle("Include pairs trading signals", value=True)
    st.divider()
    run_button = st.button("RUN RESEARCH BACKTEST", type="primary", use_container_width=True)

st.markdown("# Research terminal")
st.markdown('<div class="small-muted">MULTI-ASSET · MULTI-STRATEGY · PAPER-ONLY SIMULATION</div>', unsafe_allow_html=True)
st.warning("SIMULATION ONLY — no live broker connection, no real orders, and no promise of returns.", icon="⚠️")

if "result_bundle" not in st.session_state:
    st.session_state.result_bundle = None

if run_button:
    try:
        if source_choice == "Upload historical CSV":
            if not uploads:
                st.error("Carica almeno un CSV storico.")
                st.stop()
            market_data = uploaded_data(uploads)
            data_label = f"Uploaded historical CSV · {len(market_data)} assets"
        else:
            market_data = load_demo_data()
            data_label = "SYNTHETIC DEMO DATA — NOT REAL MARKET HISTORY"
        engine = BacktestEngine(starting_cash=float(starting_cash), commission_bps=float(commission),
                                slippage_bps=float(slippage), max_position_weight=float(max_position),
                                max_gross_exposure=float(max_gross))
        result = engine.run(market_data, Ensemble(include_pairs=include_pairs))
        st.session_state.result_bundle = (result, data_label, market_data)
        log_run(data_label, result, len(market_data), len(result.equity))
    except Exception as exc:
        st.error(f"Backtest non completato: {exc}")

bundle = st.session_state.result_bundle
if bundle is None:
    st.info("Configura i dati nella barra laterale e seleziona RUN RESEARCH BACKTEST per iniziare.")
    st.markdown("### Moduli disponibili")
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("Strategies", "4")
    c2.metric("Asset universe", "Multi-asset")
    c3.metric("Execution", "Paper only")
    c4.metric("Version", "0.5.0")
else:
    result, data_label, market_data = bundle
    metrics = result.metrics
    st.caption(f"DATASET: {data_label} · {len(market_data)} ASSETS · {len(result.equity)} OBSERVATIONS")
    cols = st.columns(5)
    cols[0].metric("Ending equity", f"${result.equity.iloc[-1]:,.0f}")
    cols[1].metric("Total return", f"{metrics['total_return']:.2%}")
    cols[2].metric("Sharpe ratio", f"{metrics['sharpe']:.2f}")
    cols[3].metric("Max drawdown", f"{metrics['max_drawdown']:.2%}")
    cols[4].metric("Annual volatility", f"{metrics['annual_volatility']:.2%}")

    tab_overview, tab_portfolio, tab_benchmark, tab_history = st.tabs(["OVERVIEW", "PORTFOLIO", "BENCHMARK", "RUN HISTORY"])
    with tab_overview:
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=result.equity.index, y=result.equity, name="QUANT ENGINE", line=dict(width=2, color="#55a6ff")))
        if result.benchmark_equity is not None:
            fig.add_trace(go.Scatter(x=result.benchmark_equity.index, y=result.benchmark_equity, name="SPY benchmark", line=dict(width=1.5, color="#d6a85f")))
        fig.update_layout(template="plotly_dark", height=420, margin=dict(l=10,r=10,t=30,b=10), yaxis_title="Virtual equity ($)", legend=dict(orientation="h"))
        st.plotly_chart(fig, use_container_width=True)
        drawdown = result.equity / result.equity.cummax() - 1
        ddfig = go.Figure(go.Scatter(x=drawdown.index, y=drawdown, fill="tozeroy", name="Drawdown", line=dict(color="#d66b72")))
        ddfig.update_layout(template="plotly_dark", height=220, margin=dict(l=10,r=10,t=25,b=10), yaxis_tickformat=".0%", title="Drawdown")
        st.plotly_chart(ddfig, use_container_width=True)
    with tab_portfolio:
        latest = result.weights.iloc[-1].sort_values(key=lambda x: x.abs(), ascending=False)
        left, right = st.columns([1,1])
        with left:
            st.subheader("Latest target weights")
            wdf = latest.rename("Target weight").to_frame()
            st.dataframe(wdf.style.format({"Target weight":"{:+.2%}"}), use_container_width=True)
        with right:
            st.subheader("Exposure profile")
            gross = float(latest.abs().sum())
            net = float(latest.sum())
            st.metric("Gross exposure", f"{gross:.1%}")
            st.metric("Net exposure", f"{net:+.1%}")
            st.metric("Estimated trading costs", f"${(result.costs * starting_cash).sum():,.2f}")
        st.download_button("Download target weights CSV", result.weights.to_csv().encode(), "quant_target_weights.csv", "text/csv")
    with tab_benchmark:
        if result.benchmark_returns is None:
            st.info("Per il confronto benchmark carica un CSV SPY.csv insieme agli altri strumenti.")
        else:
            bm = benchmark_metrics(result.returns, result.benchmark_returns)
            a,b,c,d = st.columns(4)
            a.metric("Correlation", f"{bm['correlation']:.2f}")
            b.metric("Beta", f"{bm['beta']:.2f}")
            c.metric("Information ratio", f"{bm['information_ratio']:.2f}")
            d.metric("Relative compounded return", f"{bm['active_return']:.2%}")
            st.caption("SPY is used as a benchmark only when present in the uploaded universe. Benchmark comparison is descriptive.")
    with tab_history:
        with sqlite3.connect(DB_PATH) as con:
            hist = pd.read_sql_query("SELECT created_at, data_source, assets, bars, total_return, sharpe, max_drawdown FROM runs ORDER BY id DESC LIMIT 50", con)
        if hist.empty:
            st.info("No runs logged yet.")
        else:
            st.dataframe(hist, use_container_width=True, hide_index=True)

st.divider()
st.caption("QUANT ENGINE v0.5.0 · Research software · Simulated execution only · Historical results do not predict future performance.")
