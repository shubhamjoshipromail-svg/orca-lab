#!/bin/bash
set -eu
cd "$(dirname "$0")"
export OMP_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2
python3 process.py
python3 enhanced.py
python3 analyze.py
python3 agreement.py
