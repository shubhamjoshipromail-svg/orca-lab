"""Download selected immutable Orca Lab bundles and verify before extraction."""
from pathlib import Path
import argparse, hashlib, json, shutil, urllib.request, zipfile, csv, base64, time

ROOT = Path(__file__).resolve().parents[1]
RELEASE = 'https://github.com/shubhamjoshipromail-svg/orca-lab/releases/download/v1.0.0/'
BUNDLES = {v['file'][:-4]:v for v in json.loads((ROOT/'assets.json').read_text())}

def matches(path, size, algorithm, expected):
    if not path.is_file() or path.stat().st_size != size:
        return False
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, algorithm).hexdigest() == expected

def download(url, path, size, expected, algorithm='sha256'):
    if matches(path, size, algorithm, expected):
        return
    if path.exists():
        raise FileExistsError(f'Unexpected contents in {path}. Move it aside to download again.')
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_suffix(path.suffix+'.part')
    for attempt in range(3):
        try:
            with urllib.request.urlopen(url, timeout=120) as response, part.open('wb') as out:
                shutil.copyfileobj(response, out, length=1024*1024)
            if not matches(part, size, algorithm, expected):
                raise ValueError(f'Checksum mismatch for {url}')
            part.replace(path)
            return
        except (OSError, ValueError):
            if attempt == 2:
                raise
            time.sleep(2**attempt)

def restore(name, cache):
    if name == 'recordings':
        lab = ROOT/'outputs/OrcaLab'
        with (lab/'sources.csv').open() as handle:
            for row in csv.DictReader(handle):
                if Path(row['filename']).name != row['filename']:
                    raise ValueError('Unexpected source filename')
                download(row['url'], lab/'recordings'/row['filename'], int(row['bytes']),
                         base64.b64decode(row['md5_base64']).hex(), 'md5')
        return
    meta = BUNDLES[name]
    path = cache/meta['file']
    print('Checking',path,flush=True)
    download(RELEASE+path.name,path,meta['bytes'],meta['sha256'])
    with zipfile.ZipFile(path) as arc:
        if len(arc.infolist()) != meta['files']:
            raise ValueError('Unexpected archive contents')
        for entry in arc.infolist():
            dest = ROOT/entry.filename
            if not dest.resolve().is_relative_to(ROOT) or dest.is_symlink():
                raise ValueError('Unsafe destination')
            if dest.exists():
                with arc.open(entry) as member, dest.open('rb') as existing:
                    if hashlib.file_digest(member,'sha256').digest()!=hashlib.file_digest(existing,'sha256').digest():
                        raise FileExistsError(f'Move modified file {dest} before restoring')
                continue
            dest.parent.mkdir(parents=True,exist_ok=True)
            part=dest.with_name(dest.name+'.part')
            with arc.open(entry) as member,part.open('wb') as out:
                shutil.copyfileobj(member,out)
            part.replace(dest)
    print('Restored',meta['files'],'files',flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('names',nargs='+',choices=[*BUNDLES,'all','recordings'])
    parser.add_argument('--cache',type=Path,default=ROOT/'downloads')
    args=parser.parse_args()
    for key in dict.fromkeys(k for name in args.names for k in (BUNDLES if name=='all' else [name])):
        restore(key,args.cache)
    # The historical four-buoy run reused some files from the earlier tracks study.
    if (ROOT/'work/fjord/17A.npz').exists():
        for p in (ROOT/'work/tracks').glob('[0-9]*.npz*'):
            if p.name[:-4].removesuffix('.npz')[-1:] not in 'ABCD' or p.name.split('.')[0][:-1] not in {'3','9','12','23','31','65','85'}:
                continue
            target=ROOT/'work/fjord'/p.name
            if not target.exists():
                shutil.copyfile(p,target)
