"""Generate a portable contact sheet, frame-accurate shot list, and clean cover.
Uses only the delivered movie and project media. No model needs to be open.
"""
from pathlib import Path
import argparse,os,json,subprocess as sp,sys,base64,html,csv
here=Path(__file__).resolve().parent
root=here.parent
project=root/'Project'
ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument('--movie',type=Path,default=root/'Senna_4K.mp4')
ap.add_argument('--out',type=Path,default=root)
ap.add_argument('--ffmpeg',default=os.environ.get('FFMPEG','ffmpeg'))
ap.add_argument('--ffprobe',default=os.environ.get('FFPROBE','ffprobe'))
ap.add_argument('--cover',action='store_true',help='Also extract the UHD Hero plate')
args=ap.parse_args()
if hasattr(sys.stdout,'reconfigure'):sys.stdout.reconfigure(encoding='utf8')
read=lambda p:json.loads(p.read_text(encoding='utf8'))
cut=read(here/'timeline.json')
book=read(here/'captions.json')
layers=read(project/'Graphics'/'index.json')
settings=read(here/'recipe.json')
# Zero-based local frames selected to show each operation.
moments=[55,59,75,68,143,97,80,36,40,64,38,101,29,33,107,43,73,31,34,78,159,104,76,55,39,73,89,62,151]
notes=[

'从正时链的链板和销轴切入。暖色侧光掠过链轮。',
'从侧面靠近尾翼端板，沿漆面追踪高光和标记。',
'点亮日间行车灯，拉开视角看前翼片动作。',
'相机离开灯组，第一次看清车身与前分流器。',
'延续前一个镜头，绕过车头和尾翼。环视首尾各接一个同轨迹镜头。',
'收住整圈运镜，沿左侧轮廓观察车门下窗和进气通道。',
'前铰点引导车门升起，两侧开启错开节拍。',
'从门口移入左舵座舱，观察方向盘和座椅之间的位置关系。',
'仪表绕自身转轴翻转，窄屏进入视野。',
'高光扫过中央锁止结构的棱边和轮辐根部。',
'跟随前轮转向，观察轮胎与翼子板之间的空隙。',
'沿轮轴分开轮组，卡钳单独让位。四组零件停留后复位。',
'制动盘转动，利用不动的卡钳观察盘面运动。',
'透过外侧车身观察双叉臂和减振器的相对位移。',
'纵向切面由左侧推向车身中线，交线来自模型几何。',
'从尾部显露的动力总成进入双涡轮和进排气区域。',
'曲轴转两周，凸轮轴转一周，画面标注跟随机构。',
'单独观察两列气缸内的活塞和连杆。',
'贴近左列缸盖，跟随凸轮轴转动。',
'固定切面穿过气缸，镜头收紧以观察往复运动。',
'53 组动力总成部件展开。相机按分解包围范围调节取景。',
'保留完整反向装配过程，跟随下部组件与两侧缸盖复位。',
'从动力总成回到整车，外覆盖件、轮组与座舱分开。',
'四组车轮和车身组件逐步回到装配位置。',
'展示后翼绕支点转动，再转入虚拟赛道。',
'在虚拟维修区起步，利用一排车库和起跑线建立距离感。',
'相机随车加速，背景和旋转轮辐由三维快门采样。',
'切换为路旁视角，让车身掠过镜头。',
'回到深色摄影棚，用反射、轮廓灯和片名字标收尾。']
assert len(cut)==len(moments)==len(notes)==29
out=args.out.resolve();out.mkdir(parents=True,exist_ok=True)
file=args.movie.resolve()
def tc(f):
    m,s=divmod(f//30,60)
    return f'{m//60:02d}:{m%60:02d}:{s:02d}:{f%30:02d}'
def single(path,n,size,save=None):
    # Accurate seeking from the previous keyframe. Rescale from tagged TV range.
    graph='scale='+str(size)+':-2:in_range=tv:out_range=full:in_color_matrix=bt709:out_color_matrix=bt601:flags=lanczos+accurate_rnd+full_chroma_int'
    cmd=[args.ffmpeg,'-v','error','-nostdin','-threads','2','-filter_threads','2','-ss','%.9f'%(n/30),'-i',path,
          '-map','0:v:0','-frames:v','1','-vf',graph,'-threads:v','1']
    if save:
        tmp=save.with_suffix('.working.png')
        sp.run([*cmd,'-pix_fmt','rgb24','-update','1','-y',tmp],check=True);tmp.replace(save)
    else:
        b=sp.check_output([*cmd,'-pix_fmt','yuvj444p','-q:v','2','-f','image2pipe','-c:v','mjpeg','-'])
        assert b[:2]==b'\xff\xd8' and b[-2:]==b'\xff\xd9'
        return 'data:image/jpeg;base64,'+base64.b64encode(b).decode('ascii')
def link(name,url):
    return '<a href="'+url+'">'+name+'</a>'
def mediaURL(p):
    return Path(os.path.relpath(p,out)).as_posix()
def build():
    v=json.loads(sp.check_output([args.ffprobe,'-v','error','-select_streams','v:0','-show_entries','stream=width,height,nb_frames,avg_frame_rate','-of','json',file]))['streams'][0]
    assert (v['width'],v['height'],v['nb_frames'],v['avg_frame_rate'])==(3840,2160,'3240','30/1')
    rows=[];cards=[];chapters=[]
    labels={fr:label for fr,label in book['chapters']}
    for i,(s,m,note) in enumerate(zip(cut,moments,notes),1):
        a=s['start'];b=a+s['n'];k=s['id'];name=s['title']
        if a in labels:
            chapter=labels[a];chapters.append(f'<a href="#take{i}">{len(chapters)+1:02d}　{chapter}</a>')
        assert m<s['n']
        still=single(file,a+m,768)
        print(i,name,tc(a),flush=True)




        scene='Project/Scenes/'+k+'.blend';take=link('三维镜头',scene)
        origin='原工程 4K 序列' if 'from' in s else '新渲染'
        plate='Project/Media/'+k+'.mp4';alpha='Project/Graphics/'+k+'.mov' if k in layers else ''
        links=take+link('无标注画面',plate)
        if alpha:links+=link('透明图层',alpha)
        rows.append([f'{i:02d}',k,chapter,name,tc(a),tc(b),s['n'],a+1,b,a+m+1,scene,plate,alpha,origin,note])
        title=html.escape(name)
        lens=[]

        tracks=read(project/'Scenes'/(k+'.json'))
        assert len(tracks)==b-a
        lens=[round(tracks[str(j)]['lens']*10) for j in range(b-a)]
        assert all(10<=q<=10000 for q in lens)
        focal=','.join(map(str,lens))
        cards.append(f'''<article id="take{i}" data-first="{a}" data-end="{b}" data-pick="{a+m}" data-lens="{focal}">
<a class="frame" href="{mediaURL(file)}#t={a/30:.6f},{b/30:.6f}" title="播放{title}"><img width="768" height="432" alt="{title}" src="{still}"><span>{i:02d}</span><b>▶</b></a>
<div class="body"><h2>{title}</h2><code>{tc(a)[3:]} <em>—</em> {tc(b)[3:]}　 /　{s["n"]} f</code>
<p>{note}</p><div class="meta"><span>剪辑帧 {a+1:04d} – {b:04d}</span><span>{k}</span></div><div class="links">{links}</div></div></article>''')
    assert len(chapters)==10 and rows[-1][8]==3240
    with (out/'Senna_Shots.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['序号','镜头代号','章节','镜头','入点 30fps','出点 不含','时长 帧','剪辑起始帧','剪辑结束帧 含','选图帧','工程','画面','图层','图像来源','说明'])
        writer.writerows(rows)
    markup=(here/'guide.html').read_text(encoding='utf8').replace('<!--TOC-->',''.join(chapters)).replace('<!--TAKES-->','\n'.join(cards)).replace('@@MOVIE@@',mediaURL(file))
    (out/'Senna_Shots.html').write_text(markup,encoding='utf-8')
    if args.cover:single(project/'Media'/'Hero.mp4',174,3840,out/'Senna_Poster_4K.png')
if __name__=='__main__':build()
