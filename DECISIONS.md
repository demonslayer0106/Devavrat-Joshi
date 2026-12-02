# DECISIONS

## 1. The visit: S02 (North Mesa School), pressure

On 21 March the volunteer swapped the pressure board for a spare and did not calibrate it ("didn't have the kit"). Since then S02 sits **6.3 hPa above** what the other stations imply, a clean step that was still there on 11 April. I can subtract 6.3 in code, but that assumes the *old* board was right, and no file can prove that.

![S02 pressure against the network](plots/pressure_hpa.png)

**The hour:** bring a reference barometer and the calibration kit. First, touch nothing: read S02 and the reference at the same moment and write both down with the time. If S02 reads about 6 hPa high, the new board is wrong, so calibrate it and my correction stands. If they agree, the *old* board was wrong and 1–21 March needs correcting instead. Then note the offset and time.

**Why not S03, the runner-up:** its temperature sensor froze for 80 hours and gave four impossible one-off readings, and the volunteer wrote "all good" the day after the last one. But those readings are obviously bad, so I cut them, and seven other stations still measure temperature. S02 looks fine in the data and could still be wrong. If S03 glitches again, it goes first. The rest needs no trip: S07 (ask the anemometer model), S06 (volunteer resets the clock), S05 (ask the street address).

## 2. My least certain call: S05 position (`correct` to the GPS)

The install sheet says 39.5700, −104.8957. All 1,146 GPS fixes say 39.7540, −104.8957, within 2 m, 20.5 km away.

- **For the GPS:** six weeks in a 2 m cluster, and its altitude (1644.1 m) matches the sheet's elevation (1644 m), which I'd expect to differ if the station were really 20 km away (I did not check a terrain map). The sheet digits look like a typo (39.7**5**4 vs 39.**5**7).
- **For the sheet:** the GPS latitude equals S04's (39.754) while the longitude is S05's own. That could be coincidence or a copy slip. A person wrote the sheet at install.

**What settles it:** the street address of the Eastside Rec Centre, or a phone pin from the volunteer. The data passes every test either way.

## 3. Where the AI was wrong

Both were caught by the AI itself while building the checker, not by me; I understood them afterwards from the plots.

1. **Wrong side of a step.** For S02 pressure, the first version flagged 1 March to 21 March 17:10, the period *before* the swap, because it took the longest stretch as the baseline. It looked plausible, but the log says the swap was on 21 March. The rule is now "the earlier calibration is the baseline", and the note says so.
2. **A wrong wind factor.** For S07 it printed *"factor 4.35 matches no known unit change, so there is no safe correction"*. A separate regression gave about 3.5, so the two disagreed. The bug: it kept only hours where S07's *own* wind exceeded 0.3 km/h, discarding the calm hours after the swap. Choosing hours by the *other* stations gives 3.66, close to 3.6 (m/s read as km/h).

![S07 wind against the network](plots/wind_kmh.png)

## 4. Next year, 500 stations

- **Change:** compare each station with its ~8 nearest neighbours at similar height, not the median of everyone. Run on recent days only, remember known faults so they aren't re-raised daily, and rank by hours of data affected and whether it's still happening: a short weekly list.
- **Drop:** `keep` rows and single-reading spikes from the human list (log and count them). Obvious garbage (−40 °C, humidity over 100 %) is cut silently.
- **Refuse to automate:** applying `correct` (the S02 fix is a guess about which board was right); changing a station's location in the metadata; calling a rain gauge's dumped water "real" rain.

## 5. By hand: when is the sun highest at S04 on 20 March 2025?

- S04 is at 105.146° W; the sun covers 15° per hour, so 105.146 ÷ 15 = 7 h 0 min 35 s.
- An average sun is highest at 12:00 + 7:00:35 = 19:00:35 UTC.
- In March the real sun runs about 7½ min slow (equation of time, from memory), so it peaks later: **≈ 19:08 UTC** (13:08 Mountain time; daylight saving began 9 March).
- **Check afterwards:** the median of S04's smoothed sunlight peaks, 16–25 March, is 19:05 (cloud scatter ±1 hour).

**Why it's useful:** sunlight peaks then every clear day, so it is a free clock check with no GPS. S06 after its reboot would peak around 13:08 instead of 19:08: exactly the 6-hour error.

---

### Plots (station = dark line, other stations = grey, shading = flagged)

| | |
|---|---|
| ![temp](plots/temp_c.png) | ![humidity](plots/rh_pct.png) |
| ![pressure](plots/pressure_hpa.png) | ![wind](plots/wind_kmh.png) |
| ![wind direction](plots/wind_dir_deg.png) | ![sunlight](plots/ghi_wm2.png) |
| ![rain](plots/rain_mm.png) | |
