#!/usr/bin/env python3
"""Compare every station on every metric.  Usage:

    python tools/plot_stations.py <pack_dir> [flags.csv] [out_dir]

One PNG per metric (plus a few small panels in plots/panels/ for the report). Each has one panel per station: the station (dark line) against the median of all the OTHER
stations (grey line), hourly means, so you can see where a station stops tracking its neighbours.
Windows from flags.csv are shaded (red = exclude, orange = correct, green = keep).
Pressure and temperature are shown as deviation from each station's own median so elevation does not hide the pattern.
Rain is shown as cumulative mm (a dead gauge is a flat line; a dump is a cliff).
Time axis uses the checker's clock repair, so S06 is already shifted by +6 h and the S08 replay is dropped.
"""
import glob
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import checker as C  # reuse its time-axis repair

pack = sys.argv[1]
flags_path = sys.argv[2] if len(sys.argv) > 2 else "flags.csv"
out = sys.argv[3] if len(sys.argv) > 3 else "plots"
os.makedirs(out, exist_ok=True)

ids = sorted(os.path.splitext(os.path.basename(p))[0] for p in glob.glob(os.path.join(pack, "data", "*.csv")))
frames = {}
for sid in ids:
    raw = pd.read_csv(os.path.join(pack, "data", f"{sid}.csv"), dtype=str, keep_default_na=False)
    gp = os.path.join(pack, "gps", f"{sid}.nmea")
    gps = C.parse_nmea(gp)[0] if os.path.exists(gp) else None
    frames[sid] = C.repair_time_axis(sid, raw, raw.columns[0], 10, gps, C.Flags([]))
flags = pd.read_csv(flags_path) if os.path.exists(flags_path) else pd.DataFrame()
for c in ("start_utc", "end_utc"):
    if len(flags):
        flags[c] = pd.to_datetime(flags[c])
COL = {"exclude": "#d62728", "correct": "#ff7f0e", "keep": "#2ca02c"}
METRICS = {
    "temp_c": ("Temperature (deg C), deviation from own median", "dev"),
    "pressure_hpa": ("Pressure (hPa), deviation from own median", "dev"),
    "rh_pct": ("Relative humidity (%)", "raw"),
    "wind_kmh": ("Wind speed (km/h)", "raw"),
    "wind_dir_deg": ("Wind direction (deg)", "raw"),
    "ghi_wm2": ("Sunlight GHI (W/m2), daily max", "dailymax"),
    "rain_mm": ("Rain, cumulative (mm)", "cum"),
}


def series(sid, ch, mode):
    x = frames[sid][ch]
    if mode == "dev":
        x = x - x.median()
    if mode == "cum":
        return x.fillna(0).cumsum()
    if mode == "dailymax":
        return x.resample("D").max()
    return x.resample("h").mean()


def draw(ax, S, sid, ch, small=False):
    others = S.drop(columns=sid)
    if ch != "wind_dir_deg":                       # a median of angles means nothing
        ax.plot(S.index, others.median(axis=1), color="#bbbbbb", lw=1.6, label="median of other stations")
    ax.plot(S.index, S[sid], color="#1f3b73", lw=0.9, label=sid)
    if len(flags):
        for r in flags[(flags.station_id == sid) & (flags.channel.isin([ch, "all"]))].itertuples():
            ax.axvspan(r.start_utc, max(r.end_utc, r.start_utc + pd.Timedelta(hours=3)), color=COL[r.action], alpha=0.25, lw=0)
    ax.set_title(sid, loc="left", fontsize=11, fontweight="bold")
    ax.grid(alpha=0.25)
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))


PANELS = {("pressure_hpa", "S02"), ("rain_mm", "S04"), ("rh_pct", "S05"), ("wind_kmh", "S07"), ("temp_c", "S03")}   # used by tools/build_report.py
os.makedirs(os.path.join(out, "panels"), exist_ok=True)
for ch, (title, mode) in METRICS.items():
    if not all(ch in f for f in frames.values()):
        continue
    S = pd.DataFrame({s: series(s, ch, mode) for s in ids})
    fig, axes = plt.subplots(4, 2, figsize=(15, 13), sharex=True)
    for ax, sid in zip(axes.ravel(), ids):
        draw(ax, S, sid, ch)
    axes[0, 0].legend(loc="upper right", fontsize=8)
    fig.suptitle(f"{title}  -  station vs the rest of the network\n(red shading = exclude, orange = correct, green = keep)", fontsize=13)
    fig.tight_layout(rect=[0, 0, 1, 0.95])
    fig.savefig(os.path.join(out, f"{ch}.png"), dpi=110)
    plt.close(fig)
    print("wrote", os.path.join(out, f"{ch}.png"))
    # a few small flat images for the one-page report
    for sid in ids:
        if (ch, sid) not in PANELS:
            continue
        f1, a1 = plt.subplots(figsize=(7.2, 2.15))
        draw(a1, S, sid, ch)
        a1.set_title(f"{sid}  {title.split(',')[0].split(' - ')[0]}", loc="left", fontsize=9, fontweight="bold")
        a1.tick_params(labelsize=7)
        f1.tight_layout()
        f1.savefig(os.path.join(out, "panels", f"{ch}_{sid}.png"), dpi=160)
        plt.close(f1)
