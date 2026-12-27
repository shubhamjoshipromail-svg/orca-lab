# Reproduction

Work inside studies/counter. A standard CPU environment with Python 3.11, PyTorch 2.6 or newer, NumPy, pandas and threadpoolctl suffices for the checkpoint replay.

    bash replay.sh

The replay recomputes CNN embeddings, using the Perch vectors in field.npz and comparison scores from SSL2. It overwrites result tables in this directory. The test array is condition-major in field.py order. Each block follows marks.csv. Run in a separate clean copy to retrain, since training overwrites counter.pt.

    python3 train.py

Original training used Apple MPS. Weights may vary across devices. To rebuild the background bank, install soundfile, scipy and requests, then run the following. The first argument is the local path for the NOAA annotation index. It is downloaded if missing.

    python3 ocean.py /tmp/dfo-index.csv

For Alaska extraction use the [UAF acquisition script](../robust/reserve.py) to populate WORK/uaf-reserve. The prior [swaps workflow](../swaps/) provides the pre-call crops under WORK/units/crops. Supply the same [Perch 2 ONNX conversion](https://huggingface.co/sammlapp/Perch_v2_headless) as WORK/perch.onnx. With scipy and onnxruntime installed, run the following using the path to that directory.

    python3 field.py WORK

The frozen test spectra and Perch vectors support replay without raw field audio. Credits to DFO_CRP, UAF_NGOS, JASCO/VFPA and SMRU through NOAA DCLDE. See the [project credits](../../NOTICE.md) and [SSL2 preprocessing](../ssl2/reproduce.md).
