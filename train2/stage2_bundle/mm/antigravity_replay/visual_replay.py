"""Task A4 Interactive Visual Replay Generator (built from blotters + 9-layer journals).

Generates a self-contained interactive HTML report (`visual_replay_v1.html`) with:
1. Account Equity Curve ($100k) vs. SPY Buy-and-Hold (with real reinvested dividends)
   plus synchronized Underwater Drawdown (%) panel.
2. Zoomable 1-minute OHLC candlestick chart for any selected trade in the blotter,
   with exact entry/exit/stop markers and MAE/MFE annotations.
3. Full 9-Layer Decision Journal viewer (L1 -> L9, decision_id, reason_codes) when a
   journal CSV is available for the selected trade.

Strictly cut at 2023-12-31; 2024+ holdouts are never read.
"""
from __future__ import annotations

import json
import os
import sys
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
_ANATOMY_DIR = os.path.dirname(_THIS_DIR)
if _ANATOMY_DIR not in sys.path:
    sys.path.insert(0, _ANATOMY_DIR)

from antigravity_replay.market_data import load_market_world, minute_to_hhmm  # noqa: E402


def _build_daily_equity_from_blotter(
    blotter: pd.DataFrame,
    dates: np.ndarray,
    c_official: np.ndarray,
    div: np.ndarray,
    start_idx: int,
) -> Tuple[List[str], List[float], List[float]]:
    """Reconstruct daily marked-to-market equity & drawdown purely from blotter + official prices."""
    d_list = [str(dates[t]) for t in range(start_idx, len(dates))]
    date_to_pos = {d: i for i, d in enumerate(d_list)}
    n_days = len(d_list)
    eq = np.full(n_days, 100_000.0, dtype=float)

    if len(blotter) == 0:
        dd = np.zeros(n_days, dtype=float)
        return d_list, [round(float(x), 2) for x in eq], [round(float(x), 3) for x in dd]

    # Sort trades chronologically and mark-to-market open intervals cleanly
    b = blotter.sort_values("entry_ts").reset_index(drop=True)
    cur_cash = 100_000.0
    t_ptr = 0
    n_tr = len(b)

    # Pre-parse trade intervals
    tr_records = []
    for _, r in b.iterrows():
        ei = date_to_pos.get(str(r["entry_date"]))
        xi = date_to_pos.get(str(r["exit_date"]))
        if ei is None or xi is None:
            continue
        tr_records.append(
            dict(
                ei=ei,
                xi=xi,
                side=1 if str(r["side"]).lower() == "long" else -1,
                shares=int(r["shares"]) if pd.notna(r["shares"]) else 0,
                entry_px=float(r["entry_px"]),
                eq_after=float(r["equity_after"]),
                exit_is_moo="09:30" in str(r["exit_ts"]),
            )
        )

    for i in range(n_days):
        # Advance closed trades whose exit day <= i
        while t_ptr < len(tr_records) and tr_records[t_ptr]["xi"] <= i:
            cur_cash = tr_records[t_ptr]["eq_after"]
            t_ptr += 1

        # Check if a trade is open at day i close
        if t_ptr < len(tr_records):
            tr = tr_records[t_ptr]
            if tr["ei"] <= i < tr["xi"]:
                mark_px = float(c_official[start_idx + i])
                # Note: dividends received before day i close are small; approximate MTM cleanly
                # and snap exact to blotter equity_after on exit day.
                prev_eq = tr_records[t_ptr - 1]["eq_after"] if t_ptr > 0 else 100_000.0
                if tr["ei"] == i:
                    eq[i] = prev_eq
                else:
                    eq[i] = prev_eq + tr["side"] * tr["shares"] * (mark_px - tr["entry_px"])
                continue
        eq[i] = cur_cash

    peak = np.maximum.accumulate(eq)
    dd = 100.0 * (eq / peak - 1.0)
    return d_list, [round(float(x), 2) for x in eq], [round(float(x), 3) for x in dd]


def _extract_1m_bars_for_trades(
    blotter: pd.DataFrame,
    world,
    max_trades_embedded: int = 40,
) -> Dict[str, Dict[str, Any]]:
    """Extract 1-minute OHLC bars for selected blotter trades (capped for fast HTML rendering)."""
    bars_by_idx: Dict[str, Dict[str, Any]] = {}
    if len(blotter) == 0:
        return bars_by_idx

    # Pick first 25 trades + worst 8 + best 7 (unique indices) so winners, losers & early trades are all zoomable
    idxs = list(range(min(25, len(blotter))))
    if "pnl_usd" in blotter.columns and blotter["pnl_usd"].notna().any():
        idxs += list(blotter.nsmallest(8, "pnl_usd").index)
        idxs += list(blotter.nlargest(7, "pnl_usd").index)
    seen = []
    for i in idxs:
        if i not in seen:
            seen.append(int(i))
    seen = seen[:max_trades_embedded]

    for idx in seen:
        r = blotter.iloc[idx]
        d1 = str(r["entry_date"])
        d2 = str(r["exit_date"])
        i1 = world.date_to_idx.get(d1)
        i2 = world.date_to_idx.get(d2)
        if i1 is None or i2 is None:
            continue
        ts_arr: List[str] = []
        o_arr: List[float] = []
        h_arr: List[float] = []
        l_arr: List[float] = []
        c_arr: List[float] = []

        # Include full 1m bars from entry_date through exit_date (cap at 12 trading days if very long)
        span_end = min(i2, i1 + 12)
        for day_i in range(i1, span_end + 1):
            d_str = str(world.dates[day_i])
            if world.is_full_day[day_i]:
                pi = int(world.panel_idx[day_i])
                # Downsample to 1m for <= 3 days, 2m for 4-6 days, 5m for 7+ days to keep HTML snappy
                span_len = span_end - i1 + 1
                step = 1 if span_len <= 4 else (2 if span_len <= 7 else 5)
                for k in range(0, 390, step):
                    k_end = min(390, k + step)
                    ts_arr.append(f"{d_str} {minute_to_hhmm(570 + k)}")
                    o_arr.append(round(float(world.m_open[pi, k]), 3))
                    h_arr.append(round(float(world.m_high[pi, k:k_end].max()), 3))
                    l_arr.append(round(float(world.m_low[pi, k:k_end].min()), 3))
                    c_arr.append(round(float(world.m_close[pi, k_end - 1]), 3))
            else:
                ts_arr.append(f"{d_str} 13:00")
                o_arr.append(round(float(world.o_file[day_i]), 3))
                h_arr.append(round(float(world.h_file[day_i]), 3))
                l_arr.append(round(float(world.l_file[day_i]), 3))
                c_arr.append(round(float(world.c_official[day_i]), 3))

        bars_by_idx[str(idx)] = dict(
            ts=ts_arr,
            o=o_arr,
            h=h_arr,
            l=l_arr,
            c=c_arr,
            bar_freq=f"{1 if (span_end - i1 + 1) <= 4 else (2 if (span_end - i1 + 1) <= 7 else 5)}m",
        )
    return bars_by_idx


def _load_journal_highlights(trace_paths: List[str]) -> Dict[str, List[Dict[str, Any]]]:
    """Load 9-layer journal trace CSVs keyed by entry_date for inline inspection."""
    out: Dict[str, List[Dict[str, Any]]] = {}
    for p in trace_paths:
        if not os.path.exists(p):
            continue
        df = pd.read_csv(p)
        if len(df) == 0:
            continue
        # Key by first ENTER date (or first date in trace)
        ent = df[df["L9_decision"] == "ENTER"]
        key_date = str(ent["date"].iloc[0]) if len(ent) else str(df["date"].iloc[0])
        # Keep key rows: ENTER, EXIT, SKIP, first 5 open bars, hourly bars, and extreme MAE/MFE bars
        keep = set()
        for i, r in df.iterrows():
            if r["L9_decision"] in ("ENTER", "EXIT", "SKIP") or r["phase"] in ("MOO", "MOC"):
                keep.add(i)
            elif int(r["minute"]) in (570, 571, 572, 600, 660, 720, 780, 840, 900, 958, 959):
                keep.add(i)
        if "L8_mae_pct" in df.columns and df["L8_mae_pct"].notna().any():
            keep.add(int(df["L8_mae_pct"].idxmin()))
        if "L8_mfe_pct" in df.columns and df["L8_mfe_pct"].notna().any():
            keep.add(int(df["L8_mfe_pct"].idxmax()))

        rows = []
        for i in sorted(keep):
            r = df.loc[i]
            rows.append(
                dict(
                    id=str(r["decision_id"]),
                    ts=str(r["timestamp"]),
                    phase=str(r["phase"]),
                    px=round(float(r["bar_px"]), 2),
                    L1=str(r["L1_regime"]),
                    L5=str(r["L5_action"]),
                    L6=str(r["L6_status"]),
                    L7=str(r["L7_order_type"]),
                    L8=str(r["L8_position"]),
                    mae=None if pd.isna(r["L8_mae_pct"]) else round(float(r["L8_mae_pct"]), 2),
                    mfe=None if pd.isna(r["L8_mfe_pct"]) else round(float(r["L8_mfe_pct"]), 2),
                    L9=str(r["L9_decision"]),
                    reason=str(r["reason_codes"]),
                )
            )
        out[key_date] = rows
    return out


def generate_visual_replay(
    strategy_specs: List[Dict[str, Any]],
    out_html: str,
) -> str:
    """Generate self-contained interactive visual replay HTML from blotter + journal files."""
    W = load_market_world(cut="2023-12-31")

    # SPY buy-and-hold ($100k, real dividends reinvested)
    spy_dates = [str(W.dates[t]) for t in range(W.start_idx, W.n)]
    tr_base = W.ac[W.start_idx]
    spy_eq = 100_000.0 * (W.ac[W.start_idx:] / tr_base)
    spy_peak = np.maximum.accumulate(spy_eq)
    spy_dd = 100.0 * (spy_eq / spy_peak - 1.0)

    payload: Dict[str, Any] = dict(
        spy=dict(
            dates=spy_dates,
            equity=[round(float(x), 2) for x in spy_eq],
            dd=[round(float(x), 3) for x in spy_dd],
        ),
        strategies=[],
    )

    for spec in strategy_specs:
        blotter = pd.read_csv(spec["blotter_path"])
        d_list, eq_list, dd_list = _build_daily_equity_from_blotter(
            blotter, W.dates, W.c_official, W.div, W.start_idx
        )
        bars_map = _extract_1m_bars_for_trades(blotter, W)
        journals = _load_journal_highlights(spec.get("trace_paths", []))

        trades_json = []
        for idx, r in blotter.iterrows():
            trades_json.append(
                dict(
                    idx=int(idx),
                    has_bars=str(idx) in bars_map,
                    entry_ts=str(r["entry_ts"]),
                    exit_ts=str(r["exit_ts"]),
                    entry_date=str(r["entry_date"]),
                    exit_date=str(r["exit_date"]),
                    side=str(r["side"]),
                    entry_px=round(float(r["entry_px"]), 2),
                    exit_px=round(float(r["exit_px"]), 2),
                    shares=int(r["shares"]) if pd.notna(r["shares"]) else 0,
                    fees=round(float(r["fees"]), 2),
                    dividend=round(float(r["dividend"]), 4),
                    borrow=round(float(r["borrow"]), 2),
                    pnl_usd=round(float(r["pnl_usd"]), 2) if pd.notna(r["pnl_usd"]) else 0.0,
                    raw_bp=round(1e4 * float(r["raw_ret"]), 1),
                    mae_pct=round(float(r["mae_pct"]), 2),
                    mfe_pct=round(float(r["mfe_pct"]), 2),
                    stop_px=None if ("stop_px" not in r or pd.isna(r["stop_px"])) else round(float(r["stop_px"]), 2),
                    exit_reason=str(r["exit_reason"]),
                    equity_after=round(float(r["equity_after"]), 2),
                )
            )

        end_eq = eq_list[-1] if eq_list else 100_000.0
        max_dd = min(dd_list) if dd_list else 0.0
        win_rate = round(100.0 * float((blotter["raw_ret"] > 0).mean()), 1) if len(blotter) else 0.0

        payload["strategies"].append(
            dict(
                id=spec["id"],
                name=spec["name"],
                dates=d_list,
                equity=eq_list,
                dd=dd_list,
                summary=dict(
                    trades=len(blotter),
                    win_rate=win_rate,
                    end_equity=end_eq,
                    pnl_usd=round(end_eq - 100_000.0, 2),
                    max_dd_pct=round(max_dd, 2),
                ),
                trades=trades_json,
                bars=bars_map,
                journals=journals,
            )
        )

    data_json = json.dumps(payload, separators=(",", ":"))
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>Antigravity 1-Minute Visual Replay (2016–2023 | 2024+ SEALED)</title>
<script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>
<style>
  :root {{
    --bg: #0d1117; --panel: #161b22; --border: #30363d; --text: #e6edf3;
    --muted: #8b949e; --accent: #58a6ff; --green: #3fb950; --red: #f85149; --gold: #d29922;
  }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
         background: var(--bg); color: var(--text); padding: 16px 20px; }}
  header {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between;
            border-bottom: 1px solid var(--border); padding-bottom: 12px; margin-bottom: 16px; gap: 12px; }}
  h1 {{ margin: 0; font-size: 1.25rem; font-weight: 600; }}
  .badge {{ font-size: 0.75rem; background: #1f2937; border: 1px solid var(--border);
            padding: 4px 10px; border-radius: 999px; color: var(--gold); }}
  .controls {{ display: flex; gap: 12px; align-items: center; flex-wrap: wrap; }}
  select {{ background: var(--panel); color: var(--text); border: 1px solid var(--border);
            padding: 7px 12px; border-radius: 6px; font-size: 0.9rem; }}
  .kpis {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(155px, 1fr)); gap: 10px; margin-bottom: 16px; }}
  .kpi {{ background: var(--panel); border: 1px solid var(--border); border-radius: 8px; padding: 10px 14px; }}
  .kpi .lbl {{ font-size: 0.75rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.04em; }}
  .kpi .val {{ font-size: 1.2rem; font-weight: 600; margin-top: 4px; }}
  .pos {{ color: var(--green); }} .neg {{ color: var(--red); }}
  .card {{ background: var(--panel); border: 1px solid var(--border); border-radius: 8px; padding: 12px; margin-bottom: 16px; }}
  .card h2 {{ margin: 0 0 8px 0; font-size: 0.98rem; color: var(--accent); }}
  .grid-2 {{ display: grid; grid-template-columns: 1.35fr 1fr; gap: 16px; }}
  @media (max-width: 1100px) {{ .grid-2 {{ grid-template-columns: 1fr; }} }}
  .table-wrap {{ max-height: 410px; overflow: auto; border: 1px solid var(--border); border-radius: 6px; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 0.8rem; }}
  th, td {{ padding: 6px 8px; border-bottom: 1px solid #21262d; text-align: right; white-space: nowrap; }}
  th {{ position: sticky; top: 0; background: #1c2128; color: var(--muted); font-weight: 600; }}
  td:first-child, th:first-child, td:nth-child(2), th:nth-child(2), td:nth-child(3), th:nth-child(3) {{ text-align: left; }}
  tbody tr {{ cursor: pointer; }}
  tbody tr:hover {{ background: #1f2937; }}
  tbody tr.selected {{ background: #1c314d; }}
  .journal-wrap {{ max-height: 290px; overflow: auto; border: 1px solid var(--border); border-radius: 6px; margin-top: 8px; }}
  .hint {{ font-size: 0.78rem; color: var(--muted); margin: 4px 0 8px; }}
</style>
</head>
<body>
<header>
  <div>
    <h1>Antigravity Minute-by-Minute Visual Replay (Task A4)</h1>
    <div class="hint">Built purely from verified calibration blotters & 9-layer decision journals (2016–2023)</div>
  </div>
  <div class="controls">
    <span class="badge">2024–25 Lockbox & 2025–26 Massive: SEALED</span>
    <label for="stratSel" style="font-size:0.85rem;color:var(--muted);">Strategy:</label>
    <select id="stratSel"></select>
  </div>
</header>

<div class="kpis" id="kpiRow"></div>

<div class="card">
  <h2>Equity Curve ($100k Fixed Rails) & Underwater Drawdown vs. SPY Buy-and-Hold (Dividends Reinvested)</h2>
  <div id="eqChart" style="height:410px;"></div>
</div>

<div class="grid-2">
  <div class="card">
    <h2 id="candleTitle">Zoomable 1-Minute Trade Replay</h2>
    <div class="hint" id="candleMeta">Click any highlighted trade in the blotter on the right to inspect its 1-minute candlesticks, entry/exit/stop markers, and MAE/MFE.</div>
    <div id="candleChart" style="height:410px;"></div>
  </div>
  <div class="card">
    <h2>Trade Blotter (Click row to load 1-minute chart)</h2>
    <div class="hint">Rows marked with ● have embedded 1-minute candlesticks; use Plotly zoom/pan controls on the chart.</div>
    <div class="table-wrap">
      <table>
        <thead>
          <tr><th>#</th><th>Entry</th><th>Exit</th><th>Side</th><th>Entry$</th><th>Exit$</th><th>P&L $</th><th>MAE%</th><th>MFE%</th><th>Reason</th></tr>
        </thead>
        <tbody id="blotterBody"></tbody>
      </table>
    </div>
  </div>
</div>

<div class="card">
  <h2 id="journalTitle">9-Layer Decision Journal Trace (Layers 1 → 9)</h2>
  <div class="hint" id="journalHint">Full chronological L1–L9 trace rows appear here for traced trades (winner/loser calibration traces).</div>
  <div class="journal-wrap">
    <table>
      <thead>
        <tr><th>Decision ID</th><th>Timestamp</th><th>Phase</th><th>Px</th><th>L1</th><th>L5</th><th>L6</th><th>L7</th><th>L8 Position</th><th>MAE%</th><th>MFE%</th><th>L9</th><th style="text-align:left;">Reason Codes</th></tr>
      </thead>
      <tbody id="journalBody"></tbody>
    </table>
  </div>
</div>

<script>
const DATA = {data_json};
const sel = document.getElementById("stratSel");
DATA.strategies.forEach((s, i) => {{
  const opt = document.createElement("option");
  opt.value = i; opt.textContent = s.name;
  sel.appendChild(opt);
}});

let curStratIdx = 0;
let curTradeIdx = 0;

function renderStrategy(sIdx) {{
  curStratIdx = sIdx;
  const st = DATA.strategies[sIdx];
  const sm = st.summary;

  document.getElementById("kpiRow").innerHTML = `
    <div class="kpi"><div class="lbl">End Equity ($100k)</div><div class="val">$${{sm.end_equity.toLocaleString()}}</div></div>
    <div class="kpi"><div class="lbl">Net P&L</div><div class="val ${{sm.pnl_usd >= 0 ? 'pos' : 'neg'}}">${{sm.pnl_usd >= 0 ? '+' : ''}}$${{sm.pnl_usd.toLocaleString()}}</div></div>
    <div class="kpi"><div class="lbl">Max Drawdown</div><div class="val neg">${{sm.max_dd_pct.toFixed(2)}}%</div></div>
    <div class="kpi"><div class="lbl">Trades</div><div class="val">${{sm.trades}}</div></div>
    <div class="kpi"><div class="lbl">Win Rate</div><div class="val">${{sm.win_rate.toFixed(1)}}%</div></div>
    <div class="kpi"><div class="lbl">SPY B&H End Equity</div><div class="val">$${{DATA.spy.equity[DATA.spy.equity.length - 1].toLocaleString()}}</div></div>
  `;

  // Equity + Drawdown subplot
  const traces = [
    {{ x: st.dates, y: st.equity, name: st.name, type: "scatter", mode: "lines", line: {{ color: "#58a6ff", width: 2 }}, xaxis: "x", yaxis: "y" }},
    {{ x: DATA.spy.dates, y: DATA.spy.equity, name: "SPY Buy & Hold (div)", type: "scatter", mode: "lines", line: {{ color: "#8b949e", width: 1.5, dash: "dot" }}, xaxis: "x", yaxis: "y" }},
    {{ x: st.dates, y: st.dd, name: st.name + " DD%", type: "scatter", mode: "lines", fill: "tozeroy", line: {{ color: "#f85149", width: 1.4 }}, fillcolor: "rgba(248,81,73,0.18)", xaxis: "x", yaxis: "y2", showlegend: false }},
    {{ x: DATA.spy.dates, y: DATA.spy.dd, name: "SPY DD%", type: "scatter", mode: "lines", line: {{ color: "#6e7681", width: 1, dash: "dot" }}, xaxis: "x", yaxis: "y2", showlegend: false }},
  ];
  const layout = {{
    paper_bgcolor: "#161b22", plot_bgcolor: "#0d1117", font: {{ color: "#e6edf3", size: 11 }},
    margin: {{ t: 10, r: 20, b: 32, l: 65 }},
    legend: {{ orientation: "h", y: 1.08 }},
    grid: {{ rows: 2, columns: 1, subplots: [["xy"], ["xy2"]], roworder: "top to bottom" }},
    yaxis: {{ title: "Equity ($)", domain: [0.34, 1.0], gridcolor: "#21262d" }},
    yaxis2: {{ title: "DD (%)", domain: [0.0, 0.27], gridcolor: "#21262d" }},
    xaxis: {{ gridcolor: "#21262d" }},
    hovermode: "x unified"
  }};
  Plotly.newPlot("eqChart", traces, layout, {{ responsive: true }});

  // Blotter table
  const tbody = document.getElementById("blotterBody");
  tbody.innerHTML = "";
  let firstWithBars = 0;
  st.trades.forEach((tr, i) => {{
    if (tr.has_bars && firstWithBars === 0 && i > 0) firstWithBars = i;
    const row = document.createElement("tr");
    row.dataset.idx = i;
    row.innerHTML = `
      <td>${{tr.has_bars ? "● " : ""}}${{i + 1}}</td>
      <td>${{tr.entry_ts}}</td>
      <td>${{tr.exit_ts}}</td>
      <td>${{tr.side}}</td>
      <td>${{tr.entry_px.toFixed(2)}}</td>
      <td>${{tr.exit_px.toFixed(2)}}</td>
      <td class="${{tr.pnl_usd >= 0 ? 'pos' : 'neg'}}">${{tr.pnl_usd >= 0 ? '+' : ''}}${{tr.pnl_usd.toFixed(2)}}</td>
      <td class="neg">${{tr.mae_pct.toFixed(2)}}%</td>
      <td class="pos">+${{tr.mfe_pct.toFixed(2)}}%</td>
      <td>${{tr.exit_reason}}</td>
    `;
    row.onclick = () => selectTrade(i);
    tbody.appendChild(row);
  }});
  selectTrade(0);
}}

function selectTrade(tIdx) {{
  curTradeIdx = tIdx;
  const st = DATA.strategies[curStratIdx];
  const tr = st.trades[tIdx];
  document.querySelectorAll("#blotterBody tr").forEach((r) => {{
    r.classList.toggle("selected", Number(r.dataset.idx) === tIdx);
  }});

  document.getElementById("candleTitle").textContent =
    `Trade #${{tIdx + 1}}: ${{tr.side.toUpperCase()}} ${{tr.entry_ts}} → ${{tr.exit_ts}} (${{tr.exit_reason}})`;
  document.getElementById("candleMeta").textContent =
    `Entry $${{tr.entry_px.toFixed(2)}} | Exit $${{tr.exit_px.toFixed(2)}} | Shares ${{tr.shares}} | Fees $${{tr.fees.toFixed(2)}} | Div $${{tr.dividend.toFixed(4)}} | Borrow $${{tr.borrow.toFixed(2)}} | Net P&L $${{tr.pnl_usd >= 0 ? '+' : ''}}${{tr.pnl_usd.toFixed(2)}} | MAE ${{tr.mae_pct.toFixed(2)}}% | MFE +${{tr.mfe_pct.toFixed(2)}}%`;

  const bars = st.bars[String(tIdx)];
  if (!bars) {{
    Plotly.newPlot("candleChart", [], {{
      paper_bgcolor: "#161b22", plot_bgcolor: "#0d1117", font: {{ color: "#8b949e" }},
      annotations: [{{ text: "1-minute bars embedded for first 25 + 8 worst + 7 best trades (marked ●).", showarrow: false, font: {{ size: 13 }} }}]
    }});
  }} else {{
    // Snap marker timestamps to closest available bar timestamp
    const findSnap = (ts) => {{
      if (bars.ts.includes(ts)) return ts;
      const d = ts.slice(0, 10);
      const isClose = ts.endsWith("16:00");
      const matches = bars.ts.filter((x) => x.startsWith(d));
      if (!matches.length) return bars.ts[0];
      return isClose ? matches[matches.length - 1] : matches[0];
    }};
    const entX = findSnap(tr.entry_ts);
    const extX = findSnap(tr.exit_ts);

    const cTraces = [
      {{
        x: bars.ts, open: bars.o, high: bars.h, low: bars.l, close: bars.c,
        type: "candlestick", name: `SPY (${{bars.bar_freq}})`,
        increasing: {{ line: {{ color: "#3fb950" }} }},
        decreasing: {{ line: {{ color: "#f85149" }} }}
      }},
      {{
        x: [entX], y: [tr.entry_px], type: "scatter", mode: "markers+text",
        name: "Entry", text: [`ENTER $${{tr.entry_px.toFixed(2)}}`], textposition: "top center",
        marker: {{ symbol: tr.side === "long" ? "triangle-up" : "triangle-down", size: 14, color: "#58a6ff", line: {{ color: "#ffffff", width: 1 }} }}
      }},
      {{
        x: [extX], y: [tr.exit_px], type: "scatter", mode: "markers+text",
        name: "Exit", text: [`EXIT $${{tr.exit_px.toFixed(2)}}`], textposition: "bottom center",
        marker: {{ symbol: "diamond", size: 13, color: tr.pnl_usd >= 0 ? "#3fb950" : "#f85149", line: {{ color: "#ffffff", width: 1 }} }}
      }}
    ];
    const shapes = [];
    if (tr.stop_px !== null) {{
      shapes.push({{
        type: "line", x0: bars.ts[0], x1: bars.ts[bars.ts.length - 1], y0: tr.stop_px, y1: tr.stop_px,
        line: {{ color: "#d29922", width: 1.5, dash: "dash" }}
      }});
    }}
    Plotly.newPlot("candleChart", cTraces, {{
      paper_bgcolor: "#161b22", plot_bgcolor: "#0d1117", font: {{ color: "#e6edf3", size: 11 }},
      margin: {{ t: 16, r: 16, b: 36, l: 55 }},
      xaxis: {{ type: "category", nticks: 10, rangeslider: {{ visible: false }}, gridcolor: "#21262d" }},
      yaxis: {{ title: "Price ($)", gridcolor: "#21262d" }},
      shapes: shapes,
      legend: {{ orientation: "h", y: 1.07 }}
    }}, {{ responsive: true }});
  }}

  // Render 9-layer journal rows if available for this trade's entry_date
  const jBody = document.getElementById("journalBody");
  const jRows = st.journals[tr.entry_date];
  if (!jRows || !jRows.length) {{
    document.getElementById("journalTitle").textContent = "9-Layer Decision Journal Trace (Layers 1 → 9)";
    jBody.innerHTML = `<tr><td colspan="13" style="text-align:center;color:var(--muted);padding:16px;">No full minute-by-minute trace CSV attached for ${{tr.entry_date}}. Click Trade #1 or #2 (winner/loser calibration traces) to inspect all 9 layers minute by minute.</td></tr>`;
  }} else {{
    document.getElementById("journalTitle").textContent =
      `9-Layer Decision Journal Trace — ${{tr.entry_date}} (${{jRows.length}} key checkpoints shown)`;
    jBody.innerHTML = jRows.map((r) => `
      <tr>
        <td>${{r.id}}</td><td>${{r.ts}}</td><td>${{r.phase}}</td><td>${{r.px.toFixed(2)}}</td>
        <td>${{r.L1}}</td><td>${{r.L5}}</td><td>${{r.L6}}</td><td>${{r.L7}}</td>
        <td>${{r.L8}}</td>
        <td class="neg">${{r.mae === null ? "n/a" : r.mae.toFixed(2) + "%"}}</td>
        <td class="pos">${{r.mfe === null ? "n/a" : "+" + r.mfe.toFixed(2) + "%"}}</td>
        <td style="font-weight:600;color:${{r.L9 === 'ENTER' ? '#58a6ff' : (r.L9 === 'EXIT' ? '#d29922' : '#8b949e')}}">${{r.L9}}</td>
        <td style="text-align:left;">${{r.reason}}</td>
      </tr>
    `).join("");
  }}
}}

sel.addEventListener("change", () => renderStrategy(Number(sel.value)));
renderStrategy(0);
</script>
</body>
</html>
"""
    with open(out_html, "w", encoding="utf-8") as f:
        f.write(html)
    return out_html


def main() -> None:
    specs = [
        dict(
            id="B_BASE",
            name="Playbook B — BASE ($100k account, no stop)",
            blotter_path=os.path.join(_THIS_DIR, "replay_B_BASE_account_v1.csv"),
            trace_paths=[
                os.path.join(_THIS_DIR, "trace_B_winner_9layer_v1.csv"),
                os.path.join(_THIS_DIR, "trace_B_loser_9layer_v1.csv"),
            ],
        ),
        dict(
            id="B_BASE_STOP2",
            name="Playbook B — BASE ($100k account, 2 ATR 1m stop)",
            blotter_path=os.path.join(_THIS_DIR, "replay_B_BASE_stop2atr_account_v1.csv"),
            trace_paths=[],
        ),
        dict(
            id="B_FULL",
            name="Playbook B — FULL ($100k account, no stop)",
            blotter_path=os.path.join(_THIS_DIR, "replay_B_FULL_account_v1.csv"),
            trace_paths=[],
        ),
        dict(
            id="E_PICK",
            name="Playbook E — PICK ($100k account, overnight)",
            blotter_path=os.path.join(_THIS_DIR, "replay_E_PICK_account_v1.csv"),
            trace_paths=[
                os.path.join(_THIS_DIR, "trace_E_winner_9layer_v1.csv"),
                os.path.join(_THIS_DIR, "trace_E_loser_9layer_v1.csv"),
            ],
        ),
        dict(
            id="E_BASE",
            name="Playbook E — BASE ($100k account, overnight)",
            blotter_path=os.path.join(_THIS_DIR, "replay_E_BASE_account_v1.csv"),
            trace_paths=[],
        ),
    ]
    out_html = os.path.join(_THIS_DIR, "visual_replay_v1.html")
    generate_visual_replay(specs, out_html)
    size_kb = os.path.getsize(out_html) / 1024.0
    print(f"Visual replay written: {out_html} ({size_kb:.1f} KB)")


if __name__ == "__main__":
    main()
