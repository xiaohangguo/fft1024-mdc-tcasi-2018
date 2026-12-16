"""Verify locally supplied files or fetch the pinned public PDK inputs with --fetch."""
import hashlib,io,json,sys,tarfile,urllib.request
from pathlib import Path
def require(ok,msg):
    if not ok:raise ValueError(msg)
for name,ref in json.loads(Path('sources.json').read_text()).items():
    path=Path(name)
    require(not path.is_absolute() and '..' not in path.parts,name)
    if path.exists():
        data=path.read_bytes()
    elif '--fetch' in sys.argv:
        require(ref['url'].startswith(('https://github.com/','https://raw.githubusercontent.com/')),name)
        with urllib.request.urlopen(ref['url'],timeout=60) as r:
            data=r.read()
        if 'member' in ref:
            require(hashlib.sha256(data).hexdigest()==ref['archive_sha256'],name)
            with tarfile.open(fileobj=io.BytesIO(data),mode='r:bz2') as archive:
                entry=archive.getmember(ref['member'])
                require(entry.isfile(),name)
                data=archive.extractfile(entry).read()
    else:
        raise FileNotFoundError(name)
    if 'git_blob_sha1' in ref:
        require(hashlib.sha1(b'blob %d\0'%len(data)+data).hexdigest()==ref['git_blob_sha1'],name)
    require(hashlib.sha256(data).hexdigest()==ref['sha256'],name)
    if not path.exists():
        path.parent.mkdir(exist_ok=True,parents=True)
        with path.open('xb') as dst:dst.write(data)
    print(name,'OK')
