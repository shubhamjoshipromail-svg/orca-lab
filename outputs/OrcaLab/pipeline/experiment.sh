#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
export OMP_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2
python3 pipeline/encode.py field 0 1
if [ -n "${1:-}" ]; then python3 pipeline/encode.py catalog "$1"; fi
python3 pipeline/background.py
python3 pipeline/events.py
python3 pipeline/examples.py
python3 pipeline/patch_images.py
python3 pipeline/score.py
python3 pipeline/check.py
