set -e
mkdir -p ../../outputs/OrcaLab/tracks hb
curl -fLs 'https://www.kaggle.com/api/v1/models/google/humpback-whale/tensorFlow2/humpback-whale/1/download' -o hb.tgz
tar -xzf hb.tgz -C hb
bash run
python3 screen.py
for i in 3 9 12 23 31 65 85; do python3 localize.py $i; python3 simulate.py $i; done
python3 media.py
bash finish.sh
python3 longer.py
python3 summary.py
python3 view.py
