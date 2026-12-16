set -e
while [ "$(ls crops/*.npz|wc -l|tr -d ' ')" -lt 114 ]; do sleep 5; done
sleep 2
python3 -u shapes.py > results.log 2>&1
