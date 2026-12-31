"""Frame-accurate SRT, WebVTT and MP4 chapter documents."""
import json
from pathlib import Path
here=Path(__file__).resolve().parent
info=json.loads((here/'captions.json').read_text(encoding='utf-8'))
fps=info['fps']
def tc(n,dot):
    seconds,ms=divmod(round(1000*n/fps),1000)
    mins,s=divmod(seconds,60)
    h,m=divmod(mins,60)
    return f'{h:02}:{m:02}:{s:02}{dot}{ms:03}'
def build(prefix,length):
    p=here.parent/'Subtitles'
    p.mkdir(exist_ok=True)
    for ext,dot in [('srt',','),('vtt','.')]:
        lines=['WEBVTT',''] if ext=='vtt' else []
        prev=0
        for i,(a,b,line) in enumerate(info['captions']):
            if a>=length:break
            assert prev<=a<b
            b=min(length,b)
            lines.extend([str(i+1),tc(a,dot)+' --> '+tc(b,dot),line,''])
            prev=b
        (p/(prefix+'.zh-CN.'+ext)).write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')
build('Senna',info['frames'])
lines=[';FFMETADATA1','title=迈凯伦塞纳 · P15','comment=原创三维建模展示 · 模型结构和装配演示']
cp=info['chapters']+[[info['frames'],'']]
for (start,title),(end,_) in zip(cp,cp[1:]):
    lines.extend(['[CHAPTER]',f'TIMEBASE=1/{fps}',f'START={start}',f'END={end}','title='+title])
(here/'chapters.ffmeta').write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')
