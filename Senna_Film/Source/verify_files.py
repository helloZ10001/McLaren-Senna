"""Offline, read-only handoff verification. Use --write only for a new edition."""
from pathlib import Path, PurePosixPath
from hashlib import file_digest
import argparse,re,stat,sys
root=Path(__file__).resolve().parents[1]
manifest=root/'SHA256SUMS.txt'
ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument('--write',action='store_true',help='Create a fresh handoff manifest after a new edit')
ap.add_argument('--strict',action='store_true',help='Also fail on unlisted files')
args=ap.parse_args()
if hasattr(sys.stdout,'reconfigure'):sys.stdout.reconfigure(encoding='utf8')
def regular(p):
    st=p.lstat()
    return not p.is_symlink() and not (getattr(st,'st_file_attributes',0)&getattr(stat,'FILE_ATTRIBUTE_REPARSE_POINT',1024))
def items(folder):
    for p in sorted(folder.iterdir(),key=lambda p:p.name):
        if not regular(p):raise ValueError('Do not include links or junctions: '+str(p))
        if p.is_dir():
            if p.name not in ('__pycache__','node_modules','.git'):yield from items(p)
        elif p.is_file() and p!=manifest:
            k=p.relative_to(root).as_posix()
            if any(c in k for c in '\r\n\\'):raise ValueError(k)
            yield k,p
def sha(p):
    with p.open('rb') as inp:return file_digest(inp,'sha256').hexdigest()
paths=dict(items(root))
if args.write:
    if any(k.endswith(('.blend1','.pyc','.tmp','.log','.part')) or '.working.' in k for k in paths):
        raise RuntimeError('Temporary files found. Review the folder before making a new edition.')
    temp=manifest.with_suffix('.new')
    if temp.exists():raise FileExistsError(temp)
    block=''.join(sha(p)+'  '+k+'\n' for k,p in paths.items())
    with temp.open('x',encoding='utf8',newline='\n') as out:out.write(block)
    temp.replace(manifest)
check={}
for line in manifest.read_text(encoding='utf-8-sig').splitlines():
    m=re.fullmatch(r'([a-f0-9]{64})  (.+)',line)
    if not m:raise ValueError('Malformed checksum')
    key=m.group(2)
    if key in check or PurePosixPath(key).is_absolute() or '..' in PurePosixPath(key).parts:raise ValueError(key)
    check[key]=m.group(1)
if not check:raise ValueError('Empty manifest')
bad=[]
for k,h in check.items():
    if k not in paths:bad.append('MISSING '+k)
    elif sha(paths[k])!=h:bad.append('CHANGED '+k)
extra=sorted(set(paths)-set(check))
print('Files',len(check),'listed,',len(bad),'failed,',len(extra),'extra')
for x in bad:print(x)
for k in extra[:20]:print('EXTRA '+k)
if bad or (args.strict and extra):raise SystemExit(1)
print('Verified',sum(paths[k].stat().st_size for k in check),'bytes. Manifest SHA-256',sha(manifest))
