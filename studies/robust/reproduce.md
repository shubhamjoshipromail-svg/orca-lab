# Reproduction

To rebuild [site scores](scores.csv) from the published predictions, run the following in the repository root with NumPy and pandas.

```sh
(cd studies/robust && python replay.py)
```

For training use the [discovery requirements](../../outputs/OrcaLab/discovery/code/requirements.txt) and Python 3.11 or newer. Perch runs in ONNX Runtime on CPU. Run from the root in a fresh clone. Save existing checkpoints before retraining. Floating point results may vary with platform and library versions.

```sh
python tools/fetch_assets.py research pacific
curl -fL https://huggingface.co/sammlapp/Perch_v2_headless/resolve/3308e8ec42665b725fa4d72de92d64954fa6c0cf/perch_v2_embedding_only.onnx -o outputs/OrcaLab/pipeline/perch.onnx
echo '26ec3494adc6aa693824f5cd08535f038d2cd390921da2515988d9794517ed4d  outputs/OrcaLab/pipeline/perch.onnx' | shasum -a 256 -c -
cd studies/robust
export VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=3
python gate.py
python audio.py
python train.py
python compare.py
python replay.py
python residual.py
```

[gate.py](gate.py) was also run in Colab using commit b841165 and the research release. The other scripts ran locally. The nine PyTorch state dictionaries contain the encoders and training heads. Filenames identify the **excluded** site and seed. Evaluation refits the regularized logistic probe on training examples. To load a checkpoint from this directory use the following.

```python
import torch
from train import net
model = net()
model.load_state_dict(torch.load('encoder-BP-71.pt', map_location='cpu', weights_only=True))
encoder = model.eval()[:-1]
```

## Separate audio reserve

With requests and openpyxl installed, run `python reserve.py ../../downloads/alaska` from this directory. It downloads selected PCM byte ranges from the NOAA DCLDE University of Alaska Fairbanks collection. The [provider spreadsheet](https://storage.googleapis.com/noaa-passive-bioacoustic/dclde/2027/dclde_2027_killer_whales/uaf/annotations/sar_selection_tables/Myers_DCLDE_2026_files.xlsx) supplies UTC recording dates, sites and population names. The script checks file counts and SHA-256 digests against [reserve.csv](reserve.csv). PCM is little-endian interleaved, preserving the original channels, bit depth and sampling rate. Names such as RB refer to the provider’s local codes. No model uses this archive in this study.
