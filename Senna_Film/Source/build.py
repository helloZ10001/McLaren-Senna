"""Rebuild the Senna edit on a copy of the delivery directory.

    python build.py check
    python build.py reedit --work D:/Senna_cache
    python build.py all --work D:/Senna_cache

The fast editorial path reads clean 4:4:4 plates. The full render path keeps
the UHD PNG sequence in the work folder. Neither path needs a network service.
"""
import argparse,sys,os,json,shutil,platform,subprocess,time
from pathlib import Path
src=Path(__file__).resolve().parent
home=src.parent
project=home/'Project'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
timeline=read(src/'timeline.json')
takes={s['id']:s for s in timeline}
recipe=read(src/'recipe.json')
assert set(takes)==set(recipe) and sum(s['n'] for s in timeline)==3240
ap=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('task',nargs='?',choices=['check','audio','subs','render','bake','verify-scenes','contours','graphics','conform','finish','edit','reedit','all','qc','guide','check-frames','stills','preview','orbit','compression'],default='check')
ap.add_argument('--shots',default='ALL',help='Comma-separated 3D take ids from timeline.json')
ap.add_argument('--work',type=Path,default=home.parent/'Senna_Work')
ap.add_argument('--chunk',type=int,default=45)
ap.add_argument('--cpu',action='store_true',help='Disable GPU rendering')
ap.add_argument('--replace',action='store_true',help='Recompute cached intermediates')
ap.add_argument('--original',type=Path,help='Optional 1,164 original UHD frames of the fifteen original shots')
ap.add_argument('--threads',type=int,default=5)
ap.add_argument('--ffmpeg',default=os.environ.get('FFMPEG','ffmpeg'))
ap.add_argument('--ffprobe',default=os.environ.get('FFPROBE','ffprobe'))
ap.add_argument('--node',default=os.environ.get('NODE','node'))
ap.add_argument('--blender',default=os.environ.get('BLENDER','blender'))
ap.add_argument('--every',action='store_true',help='Verify every frame of each editable scene')
ap.add_argument('--sequential',action='store_true',help='Conform clean and delivery strips separately for low-memory systems')
ap.add_argument('--out',type=Path,help='Override destination file for the assembled movie')
args=ap.parse_args()
work=args.work.resolve()
shots=list(takes) if args.shots=='ALL' else args.shots.split(',')
if not shots or set(shots)-set(takes):ap.error('Unknown shot: '+args.shots)
if args.task=='all' and set(shots)!=set(takes):ap.error('Use render, bake or conform with a subset of shots')
if args.chunk<=0 or args.threads<=0:ap.error('Invalid thread or batch size')
if platform.system()=='Windows':
    prog=Path(os.environ.get('PROGRAMFILES','C:/Program Files'))
    if not shutil.which(args.blender) and args.blender=='blender':
        args.blender=str(prog/'Blender Foundation/Blender 5.2/blender.exe')
    edge=Path(os.environ.get('PROGRAMFILES(X86)','C:/Program Files (x86)'))/'Microsoft/Edge/Application/msedge.exe'
    if edge.exists():os.environ.setdefault('CHROMIUM_PATH',str(edge))
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['PYTHONIOENCODING']='utf-8'
if hasattr(sys.stdout,'reconfigure'):sys.stdout.reconfigure(encoding='utf8')
def say(*a):print(*a,flush=True)
def run(cmd):
    cmd=list(map(str,cmd))
    say('>',subprocess.list2cmdline(cmd))
    subprocess.run(cmd,check=True)
def py(file,*opt):run([sys.executable,src/(file+'.py'),*opt])
def bl(*opt):
    run([args.blender,'-b','--factory-startup','--python-exit-code','1','--disable-autoexec',*opt])
def encode(mode,more=(),use=False,subset=shots):
    cmd=['--mode',mode,'--work',work,'--ffmpeg',args.ffmpeg,'--threads',args.threads,'--shots',','.join(subset)]
    if args.original and not use:cmd+=['--original',args.original.resolve()]
    if use:cmd+=['--use-graded']
    if args.replace or use:cmd+=['--replace']
    py('encode',*cmd,*more)
def check():
    for k in ('blender','node','ffmpeg','ffprobe'):
        x=getattr(args,k);say(k,shutil.which(x) or 'not on PATH')
    say('Workspace',work)
    for day in timeline:say('%-13s %04d–%04d  '%(day['id'],day['start'],day['start']+day['n']-1),day['title'])
    for d,ext in [('Media','mp4'),('Scenes','blend'),('Graphics','mov'),('Audio','wav')]:
        paths=list((project/d).glob('*.'+ext))
        say(d,len(paths),round(sum(p.stat().st_size for p in paths)/2**20,1),'MiB')
def audio():py('mix','--ffmpeg',args.ffmpeg)
def subs():py('subtitles')
def perform(k,dest,*opts):
    rec=recipe[k]
    model=project/'Models'/(rec['model']+'.blend')
    if not model.is_file():raise FileNotFoundError(model)
    opt=[model,'-P',src/'cinema.py','--','--shots',k,'--res',3840,'--spp',rec['spp'],'--threshold',rec['threshold'],'--out',dest,*opts]
    if args.cpu:opt+=['--cpu']
    if args.replace:opt+=['--replace']
    bl(*opt)
def contours():
    data=src/'Data/Contours'
    data.mkdir(exist_ok=True,parents=True)
    for k in ('Section','Window'):
        if k not in shots:continue
        perform(k,data,'--pose-only')
def render():
    for k in shots:
        if 'from' in takes[k] and args.original:continue
        n=takes[k]['n']
        for j in range(0,n,args.chunk):
            perform(k,work/'master','--start',j,'--stop',min(j+args.chunk,n)-1)
        if k in ('Section','Window'):
            dest=src/'Data/Contours';dest.mkdir(exist_ok=True,parents=True)
            for i in range(n):
                name=f'{k}_{i:04}.edges'
                shutil.copy2(work/'master'/name,dest/name)
def bake():
    for k in shots:perform(k,project/'Scenes','--bake')
def verify_scenes():
    for k in shots:
        bl(project/'Scenes'/(k+'.blend'),'-P',src/'inspect_scene.py','--',*(['--every'] if args.every else []))
def graphics():
    idx=project/'Graphics/index.json'
    cmd=[args.node,src/'graphics.cjs','--work',work,'--ffmpeg',args.ffmpeg]
    run([*cmd,'--index'])
    selected=[n for n in read(idx) if n in shots]
    if selected:
        run([*cmd,'--shots',','.join(selected),*(['--replace'] if args.replace else [])])
def conform():
    for mode in (['clean','master'] if args.sequential else ['both']):encode(mode)
def edit():
    bl('--app-template','Video_Editing','-P',src/'edit.py')
def finish(use=False):
    to=args.out.resolve() if args.out else home/('Senna_Reedit_4K.mp4' if use else 'Senna_4K.mp4')
    encode('finish',['--out',to],use)
def reedit():
    args.replace=True;subs();graphics()
    # Editorial reexports are assembled from the supplied grading intermediates.
    # Keep the archive master unchanged.
    encode('master',use=True,subset=list(takes));finish(True)
def qc():
    py('quality','--ffmpeg',args.ffmpeg,'--ffprobe',args.ffprobe,'--work',work,*(['--movie',args.out.resolve()] if args.out else []))
    if not args.out and all((home/'Preview'/f).exists() for f in ('Senna_Orbit_4K.mp4','Senna_Prelude_4K.mp4')):
        py('quality','--ffmpeg',args.ffmpeg,'--ffprobe',args.ffprobe,'--work',work,'--extras')
    if not args.out:
        py('soundcheck','--ffmpeg',args.ffmpeg)
        py('check_framing')
        for k in ('Section','Window'):
            if (project/'Graphics'/(k+'.mov')).exists():
                py('check_contours','--ffmpeg',args.ffmpeg,'--shot',k)
    movie=args.out.resolve() if args.out else home/'Senna_4K.mp4'
    py('joins','--ffmpeg',args.ffmpeg,'--movie',movie,'--report',home/'Quality'/('Joins.json' if not args.out else movie.stem+'-joins.json'))
def compression():
    given=['--original',args.original.resolve()] if args.original else []
    target=args.out.resolve() if args.out else home/'Senna_4K.mp4'
    if args.out:given+=['--stats',home/'Quality'/(target.stem+'-compression')]
    py('picturecheck','--work',work,'--ffmpeg',args.ffmpeg,'--movie',target,*given)
def check_frames():
    py('frames','--work',work,'--shots',args.shots,*(['--original',args.original.resolve()] if args.original else []))
def orbit():
    native=all((work/'master'/(k+'_0000.png')).exists() or (args.original and 'from' in takes[k])
               for k in ('Approach','Orbit','Profile'))
    encode('orbit',use=not native)
def stills():
    folder=home/'Stills'
    folder.mkdir(exist_ok=True,parents=True)
    for record in read(src/'stills.json'):
        k=record['name']
        if k not in shots:continue
        frame=record['frame']
        file=f'{k}_{frame:04d}.png'
        image=work/'master'/file
        if not image.exists():raise FileNotFoundError(image)
        extra=[]
        if record['alpha']:
            run([args.node,src/'graphics.cjs','--work',work,'--shots',k,'--proof',frame,'--alpha'])
            extra=['--graphics',work/'type'/file]
        py('encode','--ffmpeg',args.ffmpeg,'--work',work,'--shots',k,'--mode','proof','--image',image,
           '--out',folder/(record['dest']+'.png'),*extra)
def guide():
    if (work/'master/Hero_0174.png').exists():encode('poster')
    fallback=[] if (home/'Senna_Poster_4K.png').exists() else ['--cover']
    py('guide','--ffmpeg',args.ffmpeg,'--ffprobe',args.ffprobe,*fallback)
def publish_movie():
    # This command builds files locally. There is no upload step.
    subs();audio();bake();render();check_frames();graphics();conform();finish();encode('preview');orbit();edit();verify_scenes();qc();compression();guide();stills()
if __name__=='__main__':
    action={'check':check,'audio':audio,'subs':subs,'render':render,'bake':bake,'verify-scenes':verify_scenes,
         'contours':contours,'graphics':graphics,'conform':conform,'edit':edit,'finish':finish,'reedit':reedit,'all':publish_movie,'qc':qc,'guide':guide,'check-frames':check_frames,'compression':compression,'stills':stills,'preview':lambda:encode('preview'),'orbit':orbit}
    action[args.task]()

