"""Prepare an editable 108 second project for the web build."""
from pathlib import Path
import os, json, shutil
src=Path(__file__).resolve().parent
film=Path(os.environ.get('SENNA_FILM',src.parent)).resolve()
out=Path(os.environ.get('SENNA_WEB',src.parent.parent/'output/senna/cache')).resolve()/'public'
out.mkdir(parents=True,exist_ok=True)
timeline=json.loads((film/'Source/timeline.json').read_text(encoding='utf-8'))
assert timeline[0]['id']=='Link' and sum(x['n'] for x in timeline)==3240
for name in ('Source/timeline.json','Source/captions.json','Source/chapters.ffmeta','Senna_4K.mp4','Subtitles/Senna.zh-CN.vtt','Subtitles/Senna.zh-CN.srt'):
    p=film/name
    if not p.is_file():raise SystemExit('Restore '+name+' from the full release.')
    dest=out/p.name
    if dest.is_file() and p.samefile(dest):continue
    shutil.copyfile(p,dest)
print('Prepared '+str(out))