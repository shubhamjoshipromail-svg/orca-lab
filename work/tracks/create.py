from pathlib import Path
s=Path('challenge.py').read_text().replace('from multi import *','from veto import *').replace('c=[(similarity(a,b),match(a,b),min(a[\'frames\'],b[\'frames\'])) for a,b in candidates]', 'c=[(echo(z,a,b),match(a,b),similarity(a,b)) for a,b in candidates]').replace("s<.5 and n>=8","s<6 and n<.5").replace('s<.5','s<6').replace('min_similarity','min_echo').replace('correct_tonal','combined_correct').replace('tonal','combined').replace("f'trial","f'echo")
Path('echochallenge.py').write_text(s)
