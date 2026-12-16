#!/bin/bash
# Run in a separate copy. Requires the included WAVs, cached input arrays and final weights.
set -euo pipefail
cd "$(dirname "$0")/.."
export OMP_NUM_THREADS=3 VECLIB_MAXIMUM_THREADS=3
shasum -a 256 -c frozen.sha256 external.sha256 retrieval.sha256 prefix.sha256
python3 code/contrast.py BP
python3 code/contrast.py RB
python3 code/ep.py
python3 code/robust.py
if [[ "${1:-}" == "--encode" ]];then
 python3 code/fetch_aves.py
 for k in perch aves orca;do python3 code/bench.py "$k";done
fi
python3 code/assess.py
python3 code/verify.py
for k in perch aves orca; do python3 code/extra.py "$k";done
python3 code/transfer.py
python3 code/prefix.py
python3 code/render.py
python3 code/finalize.py
