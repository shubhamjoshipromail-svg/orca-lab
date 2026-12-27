#!/usr/bin/env bash
# Run inside studies/ssl2 using the published checkpoints, without training.
set -eu
export OPENBLAS_NUM_THREADS=1
export OMP_NUM_THREADS=2
python3 embed.py
python3 score.py
python3 checks.py
python3 sensitivity.py
python3 retention.py
python3 plot.py
