# Running Orca Lab

The repository includes the static interface, source code, notebooks, result tables, protocols and audit records. Start with a fresh clone. Python 3.11+ needs no extra packages for the viewer, downloads or basic checks.

## Check the tables first

```sh
python3 tools/verify.py
```

For an independent rerun of the last association and timing steps from the exported scores, install the small analysis environment. Run from the project root.

```sh
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 tools/replay.py
```

The replay executes in a temporary directory and compares new rows with the published tables. The 500 time rotations use a fixed seed. The screen is retrospective and sees surrounding audio. This is a reproducibility check on development data, not an evaluation on new encounters.

## Which files to download

Use `python3 tools/fetch_assets.py norway pacific tags` for the listening interface. The download script verifies [archive sizes and SHA-256 digests](assets.json) before extraction. `all` restores all nine release bundles. Allow about 8 GB for archives and extracted data. `recordings` is a separate optional fetch from NOAA. If you downloaded ZIPs manually, put them in `downloads/` or use `--cache PATH`.

| Bundle | Contents |
| --- | --- |
| norway | Listening clips and plots for Norwegian source localization, overlap, array and tracking studies |
| pacific | Orcasound clips and plots, reduced audio, call structure and sequence examples |
| tags | Movement and exchange audio and plots |
| social-inputs | The 598 four-buoy candidates, sensor geometry and temporal training features |
| tracks-inputs, fjord-inputs | Synchronized excerpts and screening outputs used in the earlier Norwegian analyses. Fetch both for the fjord run |
| winter-inputs | Seven-hydrophone calibration, natural examples and reference waveform |
| research | Feature arrays, tag splits, Pacific crops, model outputs and earlier trained classifiers |
| models | Locally trained ORCA autoencoder parameters and self-supervised training features |
| recordings | Optional full-length original WAVs fetched from [NOAA source URLs](outputs/OrcaLab/sources.csv) and checked against source MD5 values |

The original full-length tag, buoy and bottom-array recordings remain at their source archives. The AWS audio, SFU gallery, combined gallery waveform tensor, third-party pretrained weights, private correspondence, account links and machine caches are excluded. See [credits](NOTICE.md). The release contains Python model and dataset serializations. Only load trusted copies after checksum verification.

## Norway source attribution

The [portable Colab notebook](work/social/WhaleSonic125.ipynb) includes the corrected floating-point extraction and the scanner and export scripts. It fetches the public WhaleSonic subset, verifies track timestamps and emits `FjordSignals.zip` and `humpback.csv`. Running the notebook requires substantial network traffic and a working Colab runtime. The two exports can also be obtained from `social-inputs` and Git, respectively.

To rerun from those exports in a disposable clone, activate the environment above and run the following. These scripts regenerate tables and media in place.

```sh
python3 tools/fetch_assets.py social-inputs
cd work/social
python3 rebuild.py
python3 process.py
python3 compare.py
python3 confirm.py
python3 link.py
python3 timing.py
python3 guard.py
python3 publish.py audio page
python3 finalcheck.py
```

The association guard tests prefix consistency, timestamps and exact duplicate clips. It does not establish species, clock accuracy below a second, or identity. The archived simulation scripts use earlier Pacific and Norwegian inputs. The homegrown reference scores are diagnostic and are not calibrated probabilities.

## Earlier studies

Keep the original directory layout. Earlier studies use their own environments and data acquisition steps. Some scripts were written for one research run and assume an empty output directory, legacy filenames, Colab or macOS. Read the protocol before regenerating outputs. Historical freeze hashes refer to the experiment as run. The portable public copies remove local paths and notebook outputs, so they may have different file hashes.

* [Call boundary experiments](outputs/OrcaLab/experiments/Report.md) use [pipeline dependencies](outputs/OrcaLab/pipeline/requirements.txt) and the [Perch headless ONNX conversion](https://huggingface.co/sammlapp/Perch_v2_headless) as `outputs/OrcaLab/pipeline/perch.onnx`.
* [Encoder experiment](outputs/OrcaLab/ssl/README.md) includes training, a platform-specific sandbox, checkpoints and scores. Acquire AWS and SFU sources separately before full re-encoding.
* [Cross-site validation](outputs/OrcaLab/discovery/Report.md) has a [dedicated dependency list](outputs/OrcaLab/discovery/code/requirements.txt). Rebuild the gallery from the source library for re-encoding. The comparison uses a local ORCA architecture fit.
* [Tag forecasting](outputs/OrcaLab/forecast/OrcaForecast.ipynb) and [call-sequence analysis](outputs/OrcaLab/chorus/reproduce.ipynb) have separate notebooks. Their input manifests and protocols live in the corresponding folders.
* [Earlier fjord study](outputs/OrcaLab/fjord/methods.md) imports the shared modules from `work/tracks`. See [the proposed blind protocol](outputs/OrcaLab/winter/blind.md) for what remains untested.
