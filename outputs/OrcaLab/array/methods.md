# December 29 · testing a potential exchange with 16 hydrophones

**Species correction.** Field notes for recordings 31 and 65 explicitly mention humpbacks with orcas. The prior exclusion of known mixtures was incomplete. Treat the December 29 exchange as unassigned. Original analyses below are preserved for audit. See [updated analysis](../fjord/index.html).

**The original one-second localization criterion failed.** There is evidence that the dominant arrival pattern changed. We cannot determine whether the sounds were made by two orcas or whether one was responding to the other.

## What was held out

[Rychen et al., WhaleSonic](https://doi.org/10.3929/ethz-b-000722140), ETH Zürich, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The public recording is 2023-12-29--11-00-00--01-00-00.hdf5. The four GPS-tracked buoys each had four hydrophones mounted as a tetrahedron with 0.5 m edges. All 16 channels were extracted from 11:01:33 to 11:02:23 UTC, 50 seconds at 100 kHz per channel. The listening page presents the central 46 seconds on buoy C at 20 kHz with a 300 Hz high-pass and soft level normalization. All species and ambient sound are included.

The original analysis used Tetra-A on each buoy. We saved those locations before analyzing the other sensors. Tetra-B on each buoy formed a second set, Tetra-C a third and Tetra-Top a fourth. These sets are different sensors sharing the same buoy locations, recording clocks, animals and soundscape. They are not independent encounters. The common origin of times in CSV files is 11:00:05 UTC. The displayed interval begins at second 90.

## Free localization

We repeated the earlier peak selection, six-pair closure check, planar fit and tonal screen with each four-sensor set. The fixed times were 11:01:58 and 11:02:03 UTC, five seconds apart. We required recovery of both original directions within 8° in the same original seconds in at least two unused sets. No unused set recovered both even before requiring tonal support.

| Set | 113 s | 118 s | Two seconds beginning at 113 s | Two seconds beginning at 118 s |
|---|---:|---:|---:|---:|
| A, original | 313.43° | 120.72° | 308.83° | 120.72° |
| B | — | 120.66° | 313.18° | 120.57° |
| C | — | — | — | — |
| Top | — | 120.63° | 308.63° | 120.73° |

The two-second follow-up used the newer multiple-location algorithm. Its screen allows several peaks, so the difference is not attributable to window duration alone. For the longer window we report the estimate nearest the original and mark at least eight moving-ridge frames. The one-second star uses the earlier tone and geometry screen. A dash means no accepted location. All angles are clockwise from the local +Y axis. The high-band fit should not be inferred from the broad-band estimate.

## Testing a known delay pattern

We also asked a weaker question. Given the exact original six arrival differences, when did the other sensors show the strongest support? Each buoy pair contributed nine unused cross-channel combinations. We searched ±0.8 ms around the original delay, allowing for the short tetrahedral spacing. We divided each peak by the RMS of its phase-normalized correlation, then took the median across the nine combinations and across six baselines. A baseline vote requires at least five combinations reaching 4.2 RMS. Sensors and baselines are correlated. Rank over 46 seconds is descriptive, not a significance test.

| Frequency | First score / swapped time | Second score / swapped time | Rank of first / second |
|---|---:|---:|---:|
| 0.8–8.5 kHz | 6.87 / 1.75 | 18.19 / 2.49 | 1 / 1 |
| 0.8–3 kHz | 6.19 / 2.01 | 10.71 / 2.15 | 1 / 1 |
| 3–8.5 kHz | 4.90 / 1.53 | 16.09 / 2.64 | 3 / 1 |

The first broad-band pattern had support from five buoy pairs, the second from six. In the high band the first dropped to three. Both templates peaked at their intended times using only the three same-letter sets as well. Searching near known delays can recover weak peaks that unrestricted localization misses. The directions and times were selected on A in the same encounter, which strongly limits inference.

## A local direction check

We fit a three-dimensional plane wave independently on each tetrahedron using six local time differences in 100 ms windows stepped 50 ms. Only vectors with normalized slowness 0.75–1.25 and delay fit RMS at most two samples were retained. We required at least four frames and a mean vector length of at least 0.75 in each second. We compared the angle between incoming directions with the local angle predicted by the original locations at 15 m assumed depth. This assumes the buoy does not rotate appreciably over five seconds. Absolute orientation is unnecessary under that assumption. The angle table includes the original A sensor on each buoy, so this diagnostic is not independent of selection.

Only buoy B met both stability requirements. Its measured change was 106.4° versus 104.8° predicted. The other three were inconclusive. The measurements differ from the angle at the array center because each buoy sees the two fitted locations from a different position. Zero-frame rows have no measurable direction. Ignore the numerical placeholder angle when usable is false.

## Limits and reproduction

These two signals still lack caller IDs. The second failed the earlier stricter humpback screen. Even the stronger arrival evidence cannot distinguish direct sound from a reflected path, multiple emitters or a concurrent animal. Five seconds describes the selected window starts. There is no demonstrated behavioral response, meaning or grammar.

Unpack code.zip in work/tracks alongside the original four 65*.npz files, sources65.csv and multi65.csv. Run bash rerun_array.sh in the existing project. The scripts use the public ETH link, requests, h5py, NumPy, SciPy, pandas and soundfile. The protocol text and local hashes record the original decision and later diagnostics. These files are not an external preregistration. The interactive page uses a precomputed array.js and requires no network service.
