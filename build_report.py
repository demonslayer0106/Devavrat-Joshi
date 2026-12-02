#!/usr/bin/env python3
"""Build report.html (one A4 page, self-contained) from flags.csv + the plot panels.

    python tools/build_report.py <pack_dir>          (run from the repo root; needs flags.csv and plots/panels/)

The numbers in the grid come from flags.csv, so they cannot drift from what the checker found.
The wording is mine (see DECISIONS.md for the reasoning behind the S02 choice).
"""
import base64
import os
import sys

import pandas as pd

pack = sys.argv[1]
flags = pd.read_csv("flags.csv", parse_dates=["start_utc", "end_utc"])
meta = pd.read_csv(os.path.join(pack, "stations.csv")).set_index("station_id")
PERIOD_H = 42 * 24
COLS = [("temp_c", "Temp"), ("rh_pct", "Humid."), ("pressure_hpa", "Press."), ("wind_kmh", "Wind"), ("rain_mm", "Rain"), ("ghi_wm2", "Sun")]


def hours(df):
    """Total hours covered by the union of the windows in df (each window includes its last 10-minute record)."""
    iv = sorted((r.start_utc, r.end_utc + pd.Timedelta(minutes=10)) for r in df.itertuples())
    tot, cur_s, cur_e = 0.0, None, None
    for s, e in iv:
        if cur_e is None or s > cur_e:
            if cur_e is not None:
                tot += (cur_e - cur_s).total_seconds() / 3600
            cur_s, cur_e = s, e
        else:
            cur_e = max(cur_e, e)
    if cur_e is not None:
        tot += (cur_e - cur_s).total_seconds() / 3600
    return tot


def cell(sid, ch):
    f = flags[(flags.station_id == sid) & (flags.channel.isin([ch, "all"]))]
    cut = f[f.action == "exclude"]
    # a repeated block is dropped, not lost data: it costs nothing
    cut = cut[~cut.issue.str.contains("replayed")]
    cor = f[f.action == "correct"]
    if len(cut):
        pct = 100 * hours(cut) / PERIOD_H
        return "cut", f"CUT {pct:.0f}%" if pct >= 10 else f"CUT {pct:.1f}%"
    if len(cor):
        if (cor.channel == "all").any():
            return "fix", "FIX"
        return "check", "CHECK"
    return "ok", "OK"


def b64(path):
    return "data:image/png;base64," + base64.b64encode(open(path, "rb").read()).decode()


rows = ""
for sid in meta.index:
    tds = ""
    for ch, _ in COLS:
        kind, txt = cell(sid, ch)
        tds += f'<td class="{kind}">{txt}</td>'
    rows += f'<tr><th><b>{sid}</b> {meta.loc[sid, "name"]}</th>{tds}</tr>\n'
head = "".join(f"<th>{n}</th>" for _, n in COLS)

HTML = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Ridgeline network: data check, 1 Mar to 11 Apr 2025</title>
<style>
@page { size: A4; margin: 0; }
:root { --paper:#fbfaf6; --ink:#1c2230; --mute:#5d6472; --rule:#1c2230; --acc:#a63a24;
        --ok:#2f6b4f; --fix:#8a6a12; --check:#a63a24; --cut:#7a2230; }
* { box-sizing: border-box; }
html { background:#ddd; }
body { margin:0; font:8.7pt/1.36 "Helvetica Neue", Arial, sans-serif; color:var(--ink); }
.page { width:210mm; height:297mm; margin:0 auto; background:var(--paper); padding:11mm 12mm 9mm; position:relative; overflow:hidden; }
.kicker { font:600 7.2pt/1 "Helvetica Neue", Arial, sans-serif; letter-spacing:.14em; text-transform:uppercase; color:var(--mute);
          border-top:2.2px solid var(--rule); padding-top:2.2mm; display:flex; justify-content:space-between; }
h1 { font:700 17.5pt/1.12 Georgia, "Iowan Old Style", serif; margin:3mm 0 1.6mm; letter-spacing:-.01em; max-width:175mm; }
.lede { color:var(--mute); margin:0 0 3.6mm; max-width:165mm; font-size:8.6pt; }
.cols { display:grid; grid-template-columns: 113mm 1fr; gap:6mm; }
h2 { font:700 7.6pt/1 "Helvetica Neue", Arial, sans-serif; letter-spacing:.12em; text-transform:uppercase; color:var(--acc); margin:0 0 2mm; }
h2 span { color:var(--ink); }
table { border-collapse:collapse; width:100%; table-layout:fixed; font-size:7.3pt; }
col.n { width:45mm; }
th, td { padding:.85mm .6mm; border-bottom:.5px solid #cfcbc0; text-align:center; }
thead th { font-weight:600; color:var(--mute); font-size:6.6pt; text-transform:uppercase; letter-spacing:.04em; border-bottom:1.2px solid var(--rule); }
tbody th { text-align:left; font-weight:400; white-space:nowrap; font-size:7pt; overflow:hidden; text-overflow:ellipsis; }
tbody th b { font-weight:700; }
td { font-weight:600; font-size:6.3pt; white-space:nowrap; padding-left:.2mm; padding-right:.2mm; }
td.ok { color:var(--ok); font-weight:500; }
td.fix { color:var(--fix); }
td.check { color:var(--check); background:#f3e4df; }
td.cut { color:var(--cut); background:#efe3e5; }
.key { font-size:7.3pt; color:var(--mute); margin:1.6mm 0 2.4mm; }
.key b { color:var(--ink); }
ul.why { margin:0; padding:0; list-style:none; font-size:7.6pt; line-height:1.3; }
ul.why li { padding:.7mm 0; border-top:.5px solid #cfcbc0; }
ul.why b { font-weight:700; }
p { margin:0 0 2mm; }
.big { font:700 11.6pt/1.2 Georgia, serif; margin:0 0 1.5mm; }
ol { margin:0 0 2.4mm; padding-left:4.4mm; }
ol li { margin-bottom:1.2mm; }
.side h3 { font:700 7.4pt/1 "Helvetica Neue", Arial, sans-serif; letter-spacing:.1em; text-transform:uppercase; color:var(--mute); margin:3mm 0 1.4mm; }
.small { font-size:7.9pt; }
.ev { margin-top:3mm; border-top:2.2px solid var(--rule); padding-top:2.2mm; }
.grid4 { display:grid; grid-template-columns:1fr 1fr; gap:1.6mm 5mm; }
figure { margin:0; }
figure img { width:100%; display:block; border:.5px solid #cfcbc0; background:#fff; }
figcaption { font-size:7pt; color:var(--mute); margin-top:.8mm; line-height:1.25; }
figcaption b { color:var(--ink); }
.foot span:last-child { white-space:nowrap; }
.foot { position:absolute; left:12mm; right:12mm; bottom:7mm; font-size:6.8pt; color:var(--mute); border-top:.5px solid #cfcbc0; padding-top:1.6mm; display:flex; justify-content:space-between; gap:6mm; }
@media print { html { background:none; } .page { margin:0; } }
</style></head>
<body><div class="page">
<div class="kicker"><span>Ridgeline weather network &middot; data check</span><span>Readings 1 March &ndash; 11 April 2025 (UTC)</span></div>
<h1>One trip needed: S02. The rest we can do from the desk.</h1>
<p class="lede">Eight stations, six weeks, 13 real problems found (plus 3 odd-looking readings that turned out to be real weather). Most are fixed by correcting or leaving out a stretch of readings. One cannot be settled without someone standing next to the instrument.</p>

<div class="cols">
 <div>
  <h2>1 &middot; <span>What goes in the spring summary</span></h2>
  <table><colgroup><col class="n"></colgroup><thead><tr><th></th>__HEAD__</tr></thead><tbody>
  __ROWS__
  </tbody></table>
  <p class="key"><b>OK</b> use as is &nbsp; <b>FIX</b> use after a correction we are sure of &nbsp; <b>CHECK</b> corrected, but waiting on one confirmation &nbsp; <b>CUT</b> leave this stretch out (% of the six weeks)</p>
  <ul class="why">
   <li><b>S06</b> clock: after the battery swap on 24 March the logger ran 6 hours behind. GPS, the timestamps and the sunlight curve all agree, so we add 6 hours back.</li>
   <li><b>S03</b> temperature: froze at 6.5&nbsp;&deg;C for over 3 days and gave four impossible one-off readings (&minus;40 and 85&nbsp;&deg;C). Cut.</li>
   <li><b>S04</b> rain: gauge stopped recording after 23 March (leaves, found 2 April), then dumped 33&nbsp;mm when cleaned. Right total, wrong timing: use for the period total only.</li>
   <li><b>S05</b> humidity: stuck at 100&ndash;105&nbsp;% for 3&frac12; days from 7 March. Cut.</li>
   <li><b>S08</b>: nothing logged 16&ndash;18 March; 5 April appears twice (second copy dropped).</li>
   <li><b>Keep</b> the ~100&nbsp;% humidity of 30 March at S04, S05, S06: it is a real wet spell, other stations show it too.</li>
  </ul>
 </div>

 <div class="side">
  <h2>2 &middot; <span>Where the technician goes</span></h2>
  <p class="big">S02, North Mesa School &mdash; pressure.</p>
  <p>On 21 March the pressure board was swapped for a spare and never calibrated. Since then S02 reads about <b>6.3&nbsp;hPa high</b> against the other stations, and it still did on 11 April. We can subtract 6.3 in the numbers, but that quietly assumes the <i>old</i> board was the right one. No file can prove it. A reference barometer can.</p>
  <h3>The hour, in order</h3>
  <ol class="small">
   <li><b>First, touch nothing.</b> Read S02 and a reference barometer at the same moment; write both down with the time.</li>
   <li>S02 about 6 hPa above the reference: the new board is wrong. Calibrate it (bring the kit the volunteer did not have).</li>
   <li>They agree: the <i>old</i> board was wrong, so 1&ndash;21 March is what we correct instead.</li>
   <li>Write down the offset and the time, so the file can be fixed exactly.</li>
  </ol>
  <h3>Why not the runner-up, S03</h3>
  <p class="small">Its temperature faults are obviously bad readings, so we simply leave them out and seven other stations still measure temperature. If S03 glitches again it moves to the front of the queue.</p>
  <h3>By phone this week, no trip</h3>
  <p class="small"><b>S07</b> ask the anemometer model: wind reads 3.7&times; low, close to the 3.6 of m/s vs km/h. <b>S06</b> have the volunteer reset the clock. <b>S05</b> ask for the street address: the install sheet and the GPS are 20&nbsp;km apart.</p>
 </div>
</div>

<div class="ev">
 <h2>What the evidence looks like <span>(dark line = the station, grey = the other stations, shading = what we cut or corrected)</span></h2>
 <div class="grid4">
  <figure><img src="__P_S02__" alt="S02 pressure against the network"><figcaption><b>S02 pressure.</b> Tracks the others until 21 March, then sits above them for good.</figcaption></figure>
  <figure><img src="__R_S04__" alt="S04 cumulative rain"><figcaption><b>S04 rain, running total.</b> Flat for 10 days, then one jump on 2 April when the funnel was cleaned.</figcaption></figure>
  <figure><img src="__H_S05__" alt="S05 humidity"><figcaption><b>S05 humidity.</b> Pinned at the top for 3&frac12; days in early March, then back in step.</figcaption></figure>
  <figure><img src="__W_S07__" alt="S07 wind speed"><figcaption><b>S07 wind.</b> Falls to about a quarter of its usual level after the new anemometer on 26 March.</figcaption></figure>
 </div>
</div>

<div class="foot"><span>How: every station is compared with the other seven at the same moment, after the clocks are fixed. All 16 flagged periods (13 problems, 3 &ldquo;real but odd&rdquo;) are in flags.csv; code in checker.py.</span><span>Prepared by [your name]</span></div>
</div></body></html>
"""
HTML = (HTML.replace("__HEAD__", head).replace("__ROWS__", rows)
        .replace("__P_S02__", b64("plots/panels/pressure_hpa_S02.png"))
        .replace("__R_S04__", b64("plots/panels/rain_mm_S04.png"))
        .replace("__H_S05__", b64("plots/panels/rh_pct_S05.png"))
        .replace("__W_S07__", b64("plots/panels/wind_kmh_S07.png")))
open("report.html", "w").write(HTML)
print("wrote report.html", len(HTML) // 1024, "KB")
