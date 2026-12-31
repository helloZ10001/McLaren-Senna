"""P15 • 48 kHz stereo. Mix the four supplied recordings with the timed gain and panning automation."""
import argparse,json,math,os,re,subprocess,wave
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parent
parser=argparse.ArgumentParser()
parser.add_argument('--audio',type=Path,default=root.parent/'Project'/'Audio')
parser.add_argument('--out',type=Path)
parser.add_argument('--target',type=float,default=-16.0)
parser.add_argument('--ffmpeg',default=os.environ.get('FFMPEG','ffmpeg'))
opt=parser.parse_args()
dest=opt.out or opt.audio
dest.mkdir(exist_ok=True,parents=True)
rate=48000
def at(t):return int(round(t*rate))
end=at(108)
def gain(db):return 10**(db*.05)
def read(k):
    with wave.open(str(opt.audio/(k+'.wav')),'rb') as f:
        assert (rate,2,2)==(f.getframerate(),f.getnchannels(),f.getsampwidth())
        return np.frombuffer(f.readframes(f.getnframes()),'<i2').astype('f').reshape((-1,2))*(1./32768.)
bank={s:read(s) for s in ('Pulse','Air','Assembly','Slipstream')}
buses={}
cue_sheet=[]
def env(x,d,db=True):
    last=0
    for (t0,g0),(t1,g1) in zip(d,d[1:]):
        stop=min(len(x),at(t1))
        if stop>last:
            vals=np.linspace(g0,g1,stop-last,dtype='f',endpoint=False)
            x[last:stop]*=(gain(vals) if db else vals)[:,None]
        last=stop
    x[last:]*=gain(d[-1][1]) if db else d[-1][1]
def taper(x,start,tail):
    a,b=at(start),at(tail)
    if a:x[:a]*=np.sin(np.linspace(0,np.pi/2,a,dtype='f')[:,None])**2
    if b:x[-b:]*=np.cos(np.linspace(0,np.pi/2,b,dtype='f')[:,None])**2
def cue(bus,src,cin,cout,when,db,pan=0,speed=1.,attack=.006,tail=.029,reverse=False):
    if bus not in buses:buses[bus]=np.zeros((end,2),dtype='f')
    sound=bank[src][at(cin):at(cout)].copy()
    if reverse:sound=sound[::-1].copy()
    if speed!=1.:
        q=np.arange(0,len(sound)-1,speed)
        b=q.astype('i')
        sound=sound[b]+(sound[b+1]-sound[b])*(q-b).astype('f')[:,None]
    i=at(when);j=min(end,i+len(sound))
    assert 0<j and i<j
    sound=sound[:j-i]
    taper(sound,attack,tail)
    if isinstance(db,list):env(sound,db)
    else:sound*=gain(db)
    if isinstance(pan,tuple):pan=np.linspace(*pan,len(sound),dtype='f')
    sound[:,0]*=np.sqrt(1-pan)
    sound[:,1]*=np.sqrt(1+pan)
    buses[bus][max(0,i):j]+=sound[max(0,-i):]
    cue_sheet.append(dict(bus=bus,asset=src,start=round(when,6),clip=[cin,cout],speed=speed,levels=db,panning=([float(pan[0]),float(pan[-1])] if isinstance(pan,np.ndarray) else pan),reverse=reverse))
# Gain moves for the music, followed by the three effects buses.
cue('01_Score','Pulse',0,108,0,[(0.0, -1.09375), (0.56, -0.35), (2, 4), (5, 7), (7.35, 7), (9.25, -1.2), (12, -0.3), (25, -0.5), (27, -1), (28.86, -1), (32, 2.2), (38.25, 3.65), (43, 3.2), (49, 4.15), (54, 3.8), (64, 2.5), (68, 2.1), (69.15, 5.2), (74, 4.8), (80, 4.3), (83, 2.9), (84, 0.4), (85.5, 3.9), (86.75, 4.7), (87.96, -3.9), (92, -3.8), (94, -3.4), (97.84, -4), (99.65, -6.2), (100.7, -5.5), (101.84, -2.8), (102.15, 0), (103, 6), (106, 8), (107.998, 8)],attack=0.,tail=.6)
def metal(*args,**kw):cue('03_Mechanism','Assembly',*args,**kw)
def air(*args,**kw):cue('04_Space','Air',*args,**kw)
def motor(*args,**kw):cue('05_Track','Slipstream',*args,**kw)
air(4.68, 7.91, -0.165, 0.5, -0.045, 1.0, 0.035, 0.42)
metal(0.068, 3.86, -0.06, 9.3, (0.21, -0.06), 1.04, 0.145, 0.225)
air(10.38, 12.961, 2.12, -0.5, (0.43, -0.27), 1.18, 0.13, 0.45)
metal(7.76, 8.385, 6.97, 13.6, -0.11, 0.71, 0.037, 0.085)
air(8.01, 9.583, 8.28, -6, (-0.26, 0.18), 1.064, 0.12, 0.08)
air(10.46, 13.16, 15.985, -6.7, (-0.5, 0.17), 0.7, 0.38, 0.58)
air(11.275, 13.6, 21.122, -6.8, (0.39, -0.42), 1.16, 0.35, 0.32, True)
metal(8.904, 9.445, 27.82, 10, 0.12, 1.0)
metal(3.947, 7.23, 27.785, 7.1, (0.17, -0.27), 1.54, 0.21, 0.16)
metal(7.784, 8.379, 29.69, 10, -0.36, 0.72)
metal(4.12, 6.34, 31.17, -0.7, (0.06, -0.17), 1.305, 0.18, 0.42)
metal(13.399, 15.72, 32.515, 6, -0.15, 0.85, 0.075, 0.72)
metal(5.785, 6.828, 33.45, 3.8, -0.074, 1.08, 0.25, 0.12)
metal(9.0, 9.414, 34.497, 9, -0.078, 0.85)
air(10.615, 13.43, 34.283, -4.5, (-0.14, 0.17), 0.828, 0.15, 0.6)
metal(10.044, 10.891, 35.29, 0.37, 0.09, 0.84)
metal(4.27, 5.91, 38.36, -2.5, -0.18, 0.82, 0.18, 0.36, True)
metal(8.98, 9.425, 40.007, 11, -0.25, 0.94)
metal(4.267, 6.34, 40.039, 4.1, (-0.04, -0.59), 0.925, 0.12, 0.24)
metal(11.532, 12.191, 40.43, 1.1, -0.05, 0.78)
metal(7.767, 8.43, 41.626, 14, 0.47, 0.78)
air(10.672, 13.355, 41.515, -0.4, (0.26, 0.61), 1.01, 0.25, 0.29)
metal(9.001, 9.507, 43.51, 10, 0.26, 1.07)
metal(4.09, 6.916, 44.417, 5.6, (0.66, -0.03), 1.917, 0.13, 0.12)
metal(13.37, 15.548, 45.586, 8.7, -0.09, 1.0, 0.065, 0.71)
metal(0.491, 3.57, 45.936, -1.8, (0.15, -0.2), 1.785, 0.19, 0.39)
metal(5.53, 6.72, 47.655, 1.6, 0.14, 0.722, 0.16, 0.45, True)
air(10.097, 13.731, 48.369, 1.34, (0.35, -0.37), 1.065, 0.27, 0.53)
air(8.048, 9.603, 51.128, -4, (-0.28, 0.35), 0.676, 0.14, 0.175)
metal(13.35, 15.42, 54.4, 6, 0.06, 1.06, 0.065, 0.5)
metal(0.078, 3.864, 56.87, 7.25, (0.21, -0.24), 1.013, 0.15, 0.28)
metal(0.546, 3.825, 60.235, 1.29, (-0.2, 0.21), 0.737, 0.26, 0.385)
metal(0.135, 3.24, 64.961, -3.4, (0.1, -0.08), 1.0, 0.3, 0.51)
for j in range(8):
    start = 7.78 if j % 2 else 8.918
    metal(start, start + 0.46, 85.028 + j * 119 / 240 - 20, 6 + j % 2 * 3, 0.26 - j % 2 * 0.36, 1.0 + j * 0.023)
air(11.207, 13.997, 68.545, 3.5, (0.21, -0.25), 1.12, 0.09, 0.44)
metal(3.905, 7.25, 69.201, 3.7, (-0.55, 0.27), 0.848, 0.155, 0.33, True)
metal(10.06, 11.073, 69.31, 5.5, 0.15, 0.839)
metal(13.28, 15.07, 69.782, 8.2, -0.25, 0.96)
for when, pos in [(90.218, -0.44), (90.63, 0.29), (91.3, -0.28), (91.68, 0.42), (92.095, -0.25), (93.11, 0.26), (93.922, -0.12), (95.37, 0.1), (95.861, -0.15), (96.308, 0.51), (96.89, -0.52), (97.27, 0.23), (97.9, -0.45), (98.43, 0.28), (99.01, 0.13), (99.76, -0.2)]:
    n = 7.937 if pos < 0 else 9.095
    metal(n - 0.092, n + 0.274, when - 0.088 - 20, (14.8 if n < 8 else 9.38) + math.sin(when * 3.0), pos, 0.875 + 0.206 * math.sin(when * 7.8))
air(8.09, 9.61, 73.14, -5.3, (-0.29, 0.47), 0.835, 0.26, 0.12)
metal(4.081, 7.178, 76.07, 4.05, (0.42, -0.19), 1.116, 0.32, 0.15)
metal(11.54, 12.37, 77.78, 3.14, -0.13, 1.02)
metal(10.01, 10.9, 79.69, 5.34, 0.06, 1.17)
metal(13.38, 15.44, 80.333, 8.05, 0.091, 0.945, 0.055, 0.21)
metal(15.97, 18.926, 80.341, 4.12, 0, 1.17, 0.056, 0.28)
air(10.93, 13.909, 80.677, -0.25, (0.36, -0.16), 0.832, 0.23, 0.28)
metal(3.944, 7.28, 81.157, 0.8, (-0.18, 0.28), 1.162, 0.13, 0.24)
metal(8.984, 9.44, 83.393, 9, -0.13, 0.813)
air(8.2, 9.58, 84.19, -2.45, (0.3, -0.28), 0.718, 0.15, 0.085)
metal(5.607, 7.24, 84.304, 8.88, 0.1, 0.825, 0.11, 0.14)
metal(15.951, 19.795, 86.033, 6.39, -0.12, 0.99, 0.032, 0.49)
metal(4.74, 7.138, 86.574, 4, 0.14, 1.48, 0.27, 0.07)
motor(0, 9.951, 88.025, [(0, -4), (0.98, 0.15), (2.61, 0.3), (4.78, -2.0), (6.37, 6.2), (7.15, 11.0), (9.6, 12.0)], (-0.08, 0.178), 0.953, 0.162, 0.581)
air(10.24, 13.693, 90.51, -7.2, (0.18, -0.21), 0.849, 0.5, 0.48)
motor(4.75, 9.47, 92.514, [(0, -9), (0.63, -2.5), (1.84, 4), (4.2, 8.6)], (0.08, -0.26), 0.943, 0.29, 0.52)
motor(8.88, 17.865, 97.733, [(0, 5.13), (1.45, 4.3), (2.28, 1.8), (3.49, 5.2), (4.81, 2.7), (6.04, -2.2), (8.6, -4)], (-0.43, 0.55), 1.0, 0.175, 2.77)
air(4.64, 7.926, 101.77, 0.24, 0.013, 0.935, 0.098, 0.84)
fade=np.sin(np.arange(at(.06))*np.pi/(2*at(.06)))[:,None]
for bus in buses.values():bus[:len(fade)]*=fade
def analyse(y):
    call=[opt.ffmpeg,'-nostdin','-hide_banner','-f','f32le','-ar','48000','-ac','2','-i','pipe:0','-filter_threads','2',
        '-af','ebur128=peak=true:framelog=verbose','-f','null','-']
    proc=subprocess.run(call,input=y.tobytes(),capture_output=True,check=True)
    report=proc.stderr.decode('utf-8','ignore').split('Summary:')[-1]
    return tuple(float(re.search(tag+r'\s*(-?[\d.]+)',report).group(1)) for tag in ['I:', 'LRA:', 'Peak:'])
def limit(y,up,ceiling):
    # 8 ms look-ahead, linked stereo gain. No hard clipping.
    amp=gain(up)
    peak=np.abs(y).reshape((-1,96)).max(axis=1)*amp
    g=np.minimum(1.,gain(ceiling)/np.maximum(peak,1.e-8))
    for j in range(len(g)-2,-1,-1):
        if g[j]>g[j+1]:g[j]=min(g[j],g[j+1]+.068)
    release=1.-math.exp(-1/83.)
    for j in range(1,len(g)):
        if g[j]>g[j-1]:g[j]=g[j-1]+release*(g[j]-g[j-1])
    # Gain curve anticipates both adjacent windows before interpolation.
    envelope=np.minimum(np.r_[g[0],g],np.r_[g,g[-1]])
    return (np.interp(np.arange(end,dtype='i'),np.arange(len(g)+1)*48,envelope).astype('f')*amp)[:,None]
def save(name,x):
    # Signed PCM, little endian, deterministic triangular dither at the 24th bit.
    rng=np.random.default_rng(13211)
    print('writing',name,x.shape[0],'samples, peak',round(float(20*np.log10(np.max(np.abs(x)))),2),flush=True)
    assert np.max(np.abs(x))<1.,name
    with wave.open(str(dest/(name+'.wav')),'wb') as f:
        f.setnchannels(2);f.setsampwidth(3);f.setframerate(rate)
        for start in range(0,len(x),rate):
            block=x[start:start+rate].ravel()
            pcm=np.round(block*8388607.0+rng.random(len(block))-rng.random(len(block))).astype('<i4')
            f.writeframesraw(pcm.view(np.uint8).reshape(-1,4)[:,:3].tobytes())
mix=sum(buses.values())
lufs,lra,pk=analyse(mix)
print('Before mastering',lufs,lra,pk,flush=True)
up=opt.target-lufs
ceiling=-1.64
for j in range(4):
    curve=limit(mix,up,ceiling)
    # Preserve the exact sum even where effects partially cancel the score.
    stem_peak=max(float(np.max(np.abs(bus*curve))) for bus in buses.values())
    if stem_peak>.999:curve*=.999/stem_peak
    out=mix*curve
    lufs,lra,pk=analyse(out)
    print('Result',lufs,'LUFS',lra,'LU',pk,'dBTP',flush=True)
    if pk> -1.23:
        ceiling-=(pk+1.31)
    elif abs(lufs-opt.target)<.16:break
    up+=opt.target-lufs
assert pk<=-1. and abs(lufs-opt.target)<.35
for k,v in buses.items():save(k,v*curve)
save('Master',out)
(dest/'cues.json').write_text(json.dumps(dict(peak=pk,loudness=lufs,range_lu=lra,events=cue_sheet),indent=1),encoding='utf-8')
