"""Validate the four PCM stems and compare decoded sound to the edit reference.
A sample offset check on each non-silent second detects a missing leader,
an AAC priming offset, or a drift during the movie. No sound is modified.
"""
import argparse,contextlib,json,math,os,subprocess as sp,wave
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parent.parent
audio=root/'Project/Audio'
rate=48000
names=['01_Score','03_Mechanism','04_Space','05_Track']
def need(condition,*why):
    if not condition:raise ValueError(str(why))
def to_int24(buf):
    v=np.frombuffer(buf,np.uint8).reshape(-1,2,3).astype(np.int32)
    return (v[:,:,0]+(v[:,:,1]<<8)+((v[:,:,2]^128)<<16))-8388608
def level(v):
    return round(20*math.log10(max(1.e-12,float(v))),3)
def stems():
    duration=108*rate
    peaks=np.zeros(len(names))
    max_error=0;ss=0
    with contextlib.ExitStack() as stack:
        waves=[stack.enter_context(wave.open(str(audio/(n+'.wav')),'rb')) for n in names+['Master']]
        for w in waves:
            need(w.getparams()[:4]==(2,3,rate,duration),'stereo WAV parameters',w.getparams())
        for i in range(108):
            summed=np.zeros((rate,2),np.int32)
            for j,w in enumerate(waves[:-1]):
                a=to_int24(w.readframes(rate))
                summed+=a;peaks[j]=max(peaks[j],np.abs(a).max())
            error=summed-to_int24(waves[-1].readframes(rate))
            max_error=max(max_error,int(np.abs(error).max()))
            ss+=float(np.sum(error.astype(np.float64)**2))
    need(np.all((peaks>2)&(peaks<8388607)),'mute or clipped stem')
    need(max_error<=10,'unexpected channel sum',max_error)
    return dict(sample_rate=rate,stereo_samples_per_channel=duration,bit_depth=24,
                samples_per_frame=rate//30,peak_dbfs={n:level(p/8388608.) for n,p in zip(names,peaks)},
                max_sum_error_lsb=max_error,sum_error_rms_dbfs=level((ss/(2*duration))**.5/8388608.))
def measure(x,y):
    # Measure the dominant signed lag near the expected position. Blend both
    # channels after correlation so an inverted side channel cannot cancel.
    energy=float((x*x).sum())
    if energy<.000001:return None
    ua=np.fft.rfft(x,axis=0)
    ub=np.fft.rfft(y,axis=0)
    curve=np.fft.irfft((np.conj(ua)*ub).sum(axis=1),n=len(x))
    lag=int(np.argmax(curve))
    if lag>len(x)//2:lag-=len(x)
    align=float(curve[0]/max(1.e-14,math.sqrt(energy*float((y*y).sum()))))
    return lag,align
def compare(source,ref,duration,ff):
    cmd=[ff,'-v','error','-xerror','-nostdin','-i',str(source),'-map','0:a:0','-vn','-sn',
         '-ac','2','-ar',str(rate),'-c:a','pcm_f32le','-f','f32le','pipe:1']
    lags=[];corr=[];energy=error=0.
    with sp.Popen(cmd,stdout=sp.PIPE) as proc,wave.open(str(audio/(ref+'.wav')),'rb') as w:
        need(w.getparams()[:4]==(2,3,rate,rate*duration),'reference length',ref)
        for i in range(duration):
            buf=proc.stdout.read(rate*2*4)
            need(len(buf)==rate*2*4,'early audio EOF',source,i)
            actual=np.frombuffer(buf,'<f4').reshape(rate,2).astype(np.float64)
            expected=to_int24(w.readframes(rate)).astype(np.float64)/8388608.
            stats=measure(expected,actual)
            if stats is not None:
                lags.append(stats[0]);corr.append(stats[1])
            energy+=float((expected**2).sum())
            error+=float(((actual-expected)**2).sum())
        extra=proc.stdout.read()
        tail=len(extra)
        need(proc.wait()==0,'sound decode',source)
    # The Blender float WAV writer can flush a final 1024-sample buffer.
    # Accept it only after checking its length and actual level.
    if source.suffix.lower()=='.wav':
        need(tail%8==0 and tail//8<=1024,'extra mixdown samples',tail)
        if tail:need(np.abs(np.frombuffer(extra,'<f4')).max()<.00003162,'non-silent tail')
    else:
        need(tail%8==0 and tail//8<1024,'trailing audio',tail)
    need(len(lags)>=duration-2 and max(map(abs,lags))<=1,'audio offset',source,lags)
    need(min(corr)>.98,'decoded sound',source,min(corr))
    return dict(file=source.name,seconds=duration,analysed_seconds=len(lags),decoded_padding_samples=tail//8,
                offset_samples=[min(lags),max(lags)],min_correlation=round(min(corr),7),
                difference_relative_to_signal_db=level((error/max(1e-9,energy))**.5))
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--ffmpeg',default=os.environ.get('FFMPEG','ffmpeg'))
    ap.add_argument('--vse',type=Path,help='Compare a float PCM mixdown from the saved edit')
    ap.add_argument('--report',type=Path)
    a=ap.parse_args()
    data={'stems':stems()}
    data['film']=compare(root/'Senna_4K.mp4','Master',108,a.ffmpeg)
    if a.vse:data['edit']=compare(a.vse,'Master',108,a.ffmpeg)
    print(json.dumps(data,ensure_ascii=False))
    dest=a.report or (root/'Quality'/'AudioSync.json')
    dest.parent.mkdir(exist_ok=True,parents=True)
    dest.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
if __name__=='__main__':main()

