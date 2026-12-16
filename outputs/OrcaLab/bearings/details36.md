# WhaleSonic · direction audit

Development data only. Colab read the first minute of 36 seven-channel files, daily from 27 Nov 2023 through 1 Jan 2024. The UTC hour rotates through 06, 09, 12 and 15 at minute 20. Anti-alias filtering and decimation from 200 to 20 kHz were applied to five-second blocks. This discards ultrasound. Block-edge effects could contribute to spurious peaks. Exclude a minute if any of the 180 logged speaker timestamps occurs within it or within 60 seconds on either side. Unlogged sources remain possible. A date does not certify a whale encounter.

## What failed

Three original excerpts of 30 seconds each give 27 overlapping six-second windows. There were 260 qualifying pair lists out of 270. The grid tests the three strongest separated phase correlation peaks per pair from 1.2 to 8.2 kHz. It assumes 1,470 m/s, depth 15 m and a 10 m grid. The best location explained only three to five of ten pairs at 12 ms. Even at 25 ms the maximum was five. The held sensors never made this decision. For the offset diagnostic, channel j rolls by 4j seconds within the excerpt. That control can retain stationary sources. The averages are descriptive.

## Sensitivity check

For each of 15 disjoint six-second blocks from the original natural excerpts, inject a randomly selected Pacific S01 clip from the NOAA DCLDE archive with delays from a random known position. Repeat the same 15 placements across conditions. SNR is nominal in-band RMS over the clip duration relative to the whole block per channel. The echo stress test adds five independent delayed copies per channel at ±0.8 amplitude between 2 and 75 ms, renormalizing total signal energy. This is intentionally harsh and does not model real fjord acoustics. The simulator shares the detector's assumed depth and sound speed. Recovery requires both held sensors and horizontal error below 50 m. The test measures detectability of a copied waveform including its background. It cannot establish species specificity or estimate field accuracy.

## Daily sweep

Use disjoint six-second blocks. A3 and B3 must each match at least two of five delays after seven fitting pairs agree. For the control take both held sensors 18 seconds later modulo 60. The checks share fitting receivers. A pass does not uniquely identify a source.

For each local triangle test nonoverlapping seconds separately. Use three pair delays that close to within 1 ms. Accept only one feasible triple with horizontal plane-wave vector length 0.65 to 1.15. Bearing is clockwise from grid +Y. No independent receiver verifies this local estimate. Compare with rolling the third channel 13 seconds. Count every combination of three accepted seconds spanning at most five seconds with at most four degrees between any two directions. Compare with 199 random reallocations of directions to distinct seconds within the same minute and triangle. Counts overlap. Stationary machinery can produce matches. Strong echoes, near sources and multiple animals can break the assumptions.

The Google humpback detector runs only on proposed real directions and grid candidates. Each score is the maximum across three sensors in a group, using a 3.9124 s context starting three seconds before the integer second, clipped to the beginning of the minute. This is retrospective. Flag scores ≥0.10 for review. Low scores cannot exclude humpbacks, especially non-song calls. No expert or tag verified species, individual identity or behavior here. The 2025–26 recordings are outside this analysis.

## Follow-up checks chosen after seeing the seven locations

For each six-second fit, align one-second windows using predicted arrival differences relative to A1. Omit windows crossing a file edge. In each frequency band, use the strongest phase correlation peak within ±100 ms and require height above six times the median and lag within ±12 ms. The 7/10 and 2/5 per extra receiver criteria still apply. These are selected, reused data. The transient test masks 2 ms frames whose 4–9 kHz RMS exceeds five times the local 202 ms median plus 6 ms on each side per sensor. Masked fractions range from 0.03 to 0.8 percent. This does not remove all clicks.

Re-fit within 250 m per axis at 1450, 1470 and 1490 m/s and depths 5, 15, 50 and 100 m. Keep both extra-receiver checks. The shift is sensitivity to assumptions, not a confidence interval. The radius column includes alternative positions passing both extra checks and at most one fitting pair below the best, with at least seven pairs. No trajectory is smoothed or interpolated.

In each six-second block flag any humpback screening score ≥0.10 in either triangle at any of the six integer seconds. The C receiver does not contribute to this screen. All seven were flagged, with maxima 0.68–0.92. This could be a different animal in the background. The screen alone cannot identify the localized source.

Source recordings, Rychen et al. (2026), WhaleSonic, https://doi.org/10.3929/ethz-b-000722140, CC BY 4.0. See the linked Colab notebook for the 36-minute extraction. The analysis scripts expect its ZIP in Downloads, local Python dependencies, the earlier calibration excerpts, S01 clips and the local humpback SavedModel. These large dependencies are not bundled.

The final Colab cell retested 2,601 stationary positions within ±250 m per axis of (5570, −920) at the original depth and speed. Two passed all six December 17 windows. At (5570, −910) the fitting counts were 7, 10, 7, 7, 8 and 7. This retrospective compatibility check uses all receivers for selection. It cannot prove stationarity or that only one animal was present. Colab used receiver coordinates rounded to 1 mm.
