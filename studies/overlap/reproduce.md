# Reproducing the benchmark

Start in studies/overlap in a fresh clone. Use Python 3.11+, NumPy, pandas and threadpoolctl. Run the following lightweight independent check.

    python3 verify.py

For the full scoring path install PyTorch 2.6 or newer. This uses archived test spectra and frozen Perch features. It overwrites the generated CSV tables.

    python3 analyze.py
    python3 verify.py

To regenerate primary.npz and hashes.txt from the archived conditions, run archive.py before verify.py. Compare hashes to the published version before regenerating. Array rows follow marks.csv. The first 600 ms is query and the last 600 ms is endquery, both with BP. The six LK banks are same, lag150, lag300, lag450, lag600 and last. Variable donors use var as query and independent, aligned, wrong and competing as candidates. See protocol.md for assignments. Extraction records the model and waveform hashes.

For extraction, also install scipy and onnxruntime. Rebuild the local WORK inputs using the [earlier study](../counter/reproduce.md). Run in a clean separate working copy without cached condition archives, since extract.py reuses verified waveform cache entries. Original source PCM and Perch weights are not redistributed here.

    python3 extract.py WORK | tee extraction.txt
    python3 robustness.py WORK
    python3 archive.py
    python3 analyze.py
    python3 verify.py

The numerical environment, ONNX conversion and hardware can affect last digits. Date-level resampling uses one draw stream per reported group. The unit of replication for the primary test is a recording date. Trial 0 in donor_draws.csv is an implementation cross-check. Other trials are conditional perturbations of the same marks.

Source recording credit belongs to UAF and NGOS, DFO, VFPA and collaborators, and SMRU through the NOAA DCLDE challenge. See [project credits](../../NOTICE.md). For the protocol and prior development work see [Field](../counter/) and [SSL2](../ssl2/).
