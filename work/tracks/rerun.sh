set -e
mkdir -p ../../outputs/OrcaLab/overlap
for i in 3 9 12 23 31 65 85; do python3 multi.py "$i"; python3 challenge.py "$i"; done
for i in 3 65; do python3 echochallenge.py "$i"; done
for i in 9 12 23 31 85; do python3 ep.py "$i"; done
python3 metrics.py
python3 wild.py
python3 assign.py
python3 matched.py
python3 teststats.py
python3 render_overlap.py
