# Run with work/tracks and scientific dependencies in PYTHONPATH.
import acquire
from pathlib import Path
acquire.targets.update({3:2000,9:710,12:900,23:115,31:345,65:5,85:40,17:5,58:60,60:600,61:5})
for i in acquire.targets:
 for k in 'ABCD':
  acquire.fetch(i,k)
