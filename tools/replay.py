"""Replay source association, species veto and timing without modifying the archive."""
from pathlib import Path
import shutil, subprocess, sys, tempfile
import pandas as pd

src=Path(__file__).resolve().parents[1]/'work/social'
with tempfile.TemporaryDirectory() as tmp:
    for name in ['comparison.csv','humpback.csv','link.py','timing.py','controls.py']:
        shutil.copy(src/name,tmp)
    for name in ['link.py','timing.py','controls.py']:
        subprocess.run([sys.executable,name],cwd=tmp,check=True)
    for name in ['events','tracks','counts','switches','timing','controls','strict']:
        expected=pd.read_csv(src/(name+'.csv'))
        actual=pd.read_csv(Path(tmp)/(name+'.csv'))
        pd.testing.assert_frame_equal(expected,actual,check_dtype=False,rtol=1e-8,atol=1e-9)
        print('PASS',name,len(actual))
