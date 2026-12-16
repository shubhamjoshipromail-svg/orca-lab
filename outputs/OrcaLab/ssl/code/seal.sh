#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
ROOT=$(cd ../../.. && pwd)
S="(version 1)
(allow default)
(deny network*)
(deny file-read* file-write* (subpath \"$ROOT\"))
(allow file-read* (literal \"$PWD/train.npz\") (literal \"$PWD/code/net.py\") (literal \"$PWD/code/train.py\") (literal \"$PWD/code\") (literal \"$PWD\"))
(allow file-read* file-write* (subpath \"$PWD/weights\"))"
export PYTHONDONTWRITEBYTECODE=1
unset PYTHONPATH
sandbox-exec -p "$S" python3 -c 'import os,torch;print(torch.backends.mps.is_available());assert os.access("code/net.py",os.R_OK);assert not any(os.access(f,os.R_OK) for f in ("aws/test.txt","aws/test.wav","../catalog_perch.csv","code/eval.py","../../../work/catalog/index.json"));print("access checks passed")'
if [[ "${1:-}" == "train" ]]; then
shasum -a 256 -c freeze.sha256
sandbox-exec -p "$S" python3 -u code/train.py > weights/training.log
fi
