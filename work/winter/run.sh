set -e
while [[ ! -s 2023-12-19--11-50-00.npz ]]; do sleep 2;done
sleep 1
python3 geometry.py
cat natural.csv
