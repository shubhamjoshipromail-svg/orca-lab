# Contributing to Orca Lab

A useful contribution makes a specific acoustic claim easier to check. Include the recording, UTC interval, source catalog entry and any preprocessing needed to hear the effect. Do not post restricted observations or identity labels from a reserved evaluation set.

For a model change, describe the hypothesis, the data already inspected, the split unit and the baseline. Separate encounters before learning representations, normalization or thresholds. Keep calibration, species screening, source association and response prediction as distinct checks. A recording date is only a proxy for an encounter.

For response work, specify what information exists at forecast time. A detector using future audio cannot be an online feature. Preserve negative results and report denominators before and after every filter.

Run `python3 tools/verify.py` and `python3 tools/replay.py` from the repository root. For data changes, include provenance, licensing, checksums and an explanation of any changed expectations. Use a new version for revised analysis rather than replacing a published release.
