"""Five A1 sheets for the separate V8 assembly model.

Generate the 55 SVG projections and the high-resolution visibility masks with
line.cjs using the 'powertrain' argument. The PDF contains only vectors and
embedded fonts. Numbers agree with the Blender collections and the showroom.
"""
from pathlib import Path
from xml.etree import ElementTree as ET
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor as color
from reportlab.lib.units import mm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
import argparse,os,sys,math,re,json,struct,zlib
import numpy as np
HERE=Path(__file__).resolve().parent
cli=argparse.ArgumentParser()
cli.add_argument('folder',type=Path)
cli.add_argument('pdf',type=Path)
cli.add_argument('--groups',type=Path,default=HERE/'groups.json')
cli.add_argument('--fonts',type=Path,default=Path(os.getenv('WINDIR','C:/Windows'))/'Fonts')
args=cli.parse_args()
args.pdf.parent.mkdir(exist_ok=True,parents=True)
book=json.loads(args.groups.read_text(encoding='utf8'))
units={i:(k,g) for i,(k,g) in enumerate(book.items(),1)}
outer=[*range(2,9),*range(14,22),23,*range(34,42),43]
inside=[1,*range(9,14),22,*range(24,34),42,*range(44,54)]
assert sorted(outer+inside)==list(range(1,54))
for n,fn in dict(CN='Deng.ttf',CB='Dengb.ttf',A='arial.ttf',BI='arialbi.ttf',
                 B='arialbd.ttf',NB='ARIALNB.TTF',M='consola.ttf',MB='consolab.ttf').items():
    pdfmetrics.registerFont(TTFont(n,str(args.fonts/fn)))
W,H=841.,594.
INK='#122A3D';SOFT='#42586A';RULE='#C0CDD4';PAPER='#FFFFFF';ACCENT='#E64E13';LABEL='#AC3506';BLUE='#06658E'
doc=canvas.Canvas(str(args.pdf),pagesize=(W*mm,H*mm),pageCompression=1,invariant=1)
doc.setTitle('McLaren Senna   /   V8     总成分解与分件索引')
doc.setSubject('53 groups from the 2018 road car model. Independent illustrations.')
doc.setAuthor('P15    /    Senna')
labels=(
 ('动力总成分解','POWERTRAIN ASSEMBLIES'),
 ('中部总成与附件','CORE AND ANCILLARIES'),
 ('左列气缸与附件','LEFT BANK'),
 ('右列气缸与附件','RIGHT BANK'),
 ('核心机构分解','INTERNAL MECHANISM'))
def txt(x,y,s,h=5,font='CN',ink=INK,align='l',tracking=0,max_width=None):
    s=str(s)
    if max_width:
        dx=pdfmetrics.stringWidth(s,font,h)+tracking*(len(s)-1)
        if dx>max_width:h*=(max_width-tracking*(len(s)-1))/pdfmetrics.stringWidth(s,font,h)
    assert h>=3.65,(s,h)
    for ch in s:
        if not pdfmetrics.getFont(font).face.charToGlyph.get(ord(ch)):raise ValueError((ch,font,s))
    dx=pdfmetrics.stringWidth(s,font,h)+tracking*(len(s)-1)
    x-=dx*{'l':0,'r':1,'c':.5}[align]
    assert x>1 and x+dx<W-1 and h<=y<H-1,(x,y,dx,s)
    doc.setFillColor(color(ink))
    t=doc.beginText(x,H-y)
    t.setFont(font,h);t.setCharSpace(tracking);t.textOut(s);t.setCharSpace(0)
    doc.drawText(t)
    return dx
def line(x,y,u,v,col=RULE,w=.25):
    doc.setLineWidth(w);doc.setStrokeColor(color(col))
    doc.line(x,H-y,u,H-v)
def disk(x,y,r,ink):
    doc.setFillColor(color(ink))
    doc.circle(x,H-y,r,fill=1,stroke=0)
def jump(name,x,y,w,h):
    doc.linkRect('',name,(x,H-y-h,x+w,H-y),relative=1,thickness=0)
def page(i):
    name='p'+str(i);title,cap=labels[i-1]
    doc.bookmarkPage(name);doc.addOutlineEntry('%02d    %s'%(i,title),name,level=0,closed=i in (2,3,4))
    doc.saveState();doc.scale(mm,mm);doc.setLineJoin(1);doc.setLineCap(1)
    txt(19,24,'SENNA',12.2,'BI',INK,'l',-.38)
    txt(71,23.6,'P15',6,'MB',LABEL,'l',.62)
    line(93,14,93,26,INK,.44)
    txt(101,23.3,'McLaren   /   M840TR   /   2018',4.6,'MB',SOFT,'l',.2)
    txt(420.5,23.8,title,9,'CB',INK,'c',.3)
    txt(773,23.1,cap,4.7,'MB',SOFT,'r',.45)
    txt(822,24.3,'%02d'%i,12,'NB',INK,'r')
    line(19,32,822,32,INK,.48);line(19,32,88,32,ACCENT,1.3)
    line(19,568,822,568,INK,.4)
    for x in (19,219.75,420.5,621.25,822):
        line(x,30.4,x,33.6,INK,.34);line(x,566.4,x,569.6,INK,.34)
    txt(19,580.2,'按 A1 原尺寸打印。编号对应 V8 工程的集合与展厅分组。运动和内部结构供观察，分解次序仅用于展示。',4.25,'CN',SOFT)
    for j,q in enumerate(('01   总成','02   中部','03   左列','04   右列','05   核心'),1):
        x=440+(j-1)*46
        txt(x,580.2,q,4.5,'CB',LABEL if j==i else BLUE)
        jump('p'+str(j),x-2,572,38,12)
    txt(822,580.2,'M840TR   /   A1   /   841 × 594 mm',4.65,'MB',INK,'r',.1)
def done():
    doc.restoreState();doc.showPage()
def art(name,cx,cy,width,height,ratio=None,w=1):
    f=args.folder/(name+'.svg')
    root=ET.parse(f).getroot()
    x=float(root.get('width')[:-2]);y=float(root.get('height')[:-2])
    if not ratio:
        scales=(.5,.6,.7,.8,1,1.2,1.25,1.5,1.75,2,2.25,2.5,2.75,3,3.25,3.5,3.75,4,4.5,5,5.5,6,6.5,7,7.5,8,9,10,11,12,14,16)
        ratio=next(n for n in scales if n>=max(x/width,y/height))
    wid,hei=x/ratio,y/ratio
    assert wid<=width+.1 and hei<=height+.1,(name,wid,hei,width,height)
    a=wid/5000.
    doc.saveState();doc.translate(cx-wid*.5,H-cy+hei*.5);doc.scale(a,-a)
    weights={'through-glass':.096,'crease':.132,'edge':.198,'outline':.382,'section':.51}
    count=0
    for layer in root.findall('{*}path'):
        doc.setLineWidth(weights[layer.get('id')]*w/a);doc.setStrokeColor(color(layer.get('stroke')))
        commands=[]
        for path in layer.get('d').split('M')[1:]:
            seq=path.split('L')
            commands.append(seq[0]+' m '+' '.join(q+' l' for q in seq[1:]))
            count+=1
            if len(commands)>=360:doc._code.append(' '.join(commands)+' S');commands=[]
        if commands:doc._code.append(' '.join(commands)+' S')
    doc.restoreState()
    assert count>3,(name,count)
    return wid,hei,ratio


def leaders(name,cx,cy,w,h,included):
    # Callout targets are actual visible faces, not the centres of possibly
    # hollow bounding boxes. Find white space close to the right component.
    raw=(args.folder/(name+'.vis')).read_bytes()
    nx,ny=struct.unpack('<II',raw[:8])
    vis=np.frombuffer(zlib.decompress(raw[8:]),dtype=np.uint8).reshape(ny,nx)
    rng=np.random.default_rng(15)
    step=3
    s=vis[::step,::step]
    n,m=s.shape
    area=np.pad((s>0).astype('i').cumsum(0,dtype='i').cumsum(1,dtype='i'),((1,0),(1,0)))
    pix=nx/w/step
    x0,y0=cx-w/2,cy-h/2
    def ix(a):return np.clip(((a-x0)*pix).round().astype('i'),0,m)
    def iy(a):return np.clip(((a-y0)*pix).round().astype('i'),0,n)
    def occ(x,y,margin):
        l,r=ix(x-margin),ix(x+margin)
        d,u=iy(y-margin),iy(y+margin)
        return (area[u,r]+area[d,l]-area[u,l]-area[d,r])/pix**2
    tally=np.bincount(s.ravel())
    picked={}
    for k in sorted(included,key=lambda a:tally[a]):
        y,x=np.where(s==k)
        assert len(x)>8,k
        x,y=x0+x/pix,y0+y/pix
        a,b=np.median(x),np.median(y)
        order=rng.choice(len(x),min(len(x),98),replace=False)
        x=x[order];y=y[order]
        ang=np.arange(8)*(math.pi/4)
        d=np.array([15,19,24,30,37,46,55,68,83,104],float)
        startx,dirn,r=np.meshgrid(x,ang,d,indexing='ij')
        starty=np.broadcast_to(y[:,None,None],startx.shape)
        x,y,f,r=(q.ravel() for q in (startx,starty,dirn,r))
        u,v=x+np.cos(f)*r,y+np.sin(f)*r
        score=np.abs(r-20)*.9+np.hypot(x-a,y-b)*.16+occ(u,v,8.)*260
        score+=((u<30)|(u>592)|(v<73)|(v>533))*1e6
        # Aim at well-supported portions of thin and irregular outlines.
        score+=np.maximum(0.,6-occ(x,y,1.55))*1.1
        for f in np.linspace(.14,.94,12):
            i=np.minimum(iy(y+(v-y)*f),n-1)
            j=np.minimum(ix(x+(u-x)*f),m-1)
            ok=s[i,j]
            score+=np.where(ok==0,0,np.where(ok==k,2.2,92.))
        for a1,b1,a2,b2 in picked.values():
            score+=np.maximum(0,17-np.hypot(a2-u,b2-v))*1000
            l=(a2-a1);d=(b2-b1)
            w1=np.clip(((u-a1)*l+(v-b1)*d)/(l*l+d*d),0,1)
            score+=(np.hypot(u-a1-l*w1,v-b1-d*w1)<9)*1e5
            w2=np.clip(((a2-x)*(u-x)+(b2-y)*(v-y))/(r*r),0,1)
            score+=(np.hypot(a2-x-(u-x)*w2,b2-y-(v-y)*w2)<9)*1e5
            left1=(x-a1)*d-(y-b1)*l;left2=(u-a1)*d-(v-b1)*l
            left3=(a1-x)*(v-y)-(b1-y)*(u-x);left4=(a2-x)*(v-y)-(b2-y)*(u-x)
            score+=((left1*left2<0)&(left3*left4<0))*1e5
        j=score.argmin()
        if score[j]>65:print('Callout',k,'score',round(float(score[j]),1),flush=True)
        assert score[j]<1e5,k
        picked[k]=[float(a[j]) for a in [x,y,u,v]]
    for k,(x,y,u,v) in picked.items():
        line(x,y,u,v,PAPER,1.14);line(x,y,u,v,BLUE,.36)
        disk(x,y,1.73,PAPER);disk(x,y,1.29,LABEL)
        disk(u,v,6.82,PAPER);disk(u,v,6.32,INK)
        txt(u,v+1.8,f'{k:02}',5.65,'MB',PAPER,'c')
        jump('u'+str(k),u-7,v-7,14,14)

def index(num,name,indices,factor):
    page(num)
    title='外围管路与附件' if num==1 else '缸体、配气与曲柄连杆'
    total=sum(len(units[i][1]['objects']) for i in indices)
    txt(19,47.5,'A' if num==1 else 'B',6.2,'MB',LABEL)
    txt(29,47.5,title,6.55,'CB')
    txt(603,47.5,'1 : '+str(factor),5.5,'MB',SOFT,'r')
    line(19,55,603,55,RULE)
    line(613,41,613,559,RULE)
    wid,hei,_=art(name,311,297,581,473,ratio=factor,w=.88)
    leaders(name,311,297,wid,hei,indices)
    if num==1:
        a='整机位于 100% 展开位置。图中标注外围各组，缸体内部与两列正时传动见第 5 页。'
        b='在展厅打开“部件控制 → 独立总成 → V8 分组查看”，选择相同编号即可转动、查看或导出该组。'
    else:
        a='核心视图隐藏进排气、变速箱和部分附件。左右按驾驶者面朝车头时的方向划分。'
        b='在展厅选择“V8 核心分解”，拖动分解滑杆。点“运转”可观察曲轴、活塞、气门和两条正时链的联动。'
    line(19,539,603,539)
    txt(19,548.8,a,5.1,'CB')
    txt(19,557.6,b,4.7,'CN',SOFT)
    txt(603,557.4,'M840TR   ·   90° V8   /   3,499',5.25,'MB',SOFT,'r',.24)
    left,right=624,822
    txt(left,47.5,'分组索引',6.6,'CB')
    txt(right,47.2,f'{len(indices)}  GROUPS    /    {total:,}  PARTS',4.7,'MB',SOFT,'r',.18)
    line(left,55,right,55,INK,.4)
    txt(left,64,'编号',4.5,'CB',SOFT)
    txt(left+23,64,'分组',4.5,'CB',SOFT)
    txt(right-67,64,'分件数',4.5,'CB',SOFT,'r')
    txt(right-4,64,'展开区间',4.5,'CB',SOFT,'r')
    row=461/len(indices)
    for j,k in enumerate(indices):
        key,d=units[k];y=69+row*(j+.5)
        line(left,y-row/2,right,y-row/2)
        txt(left+1,y+1.9,f'{k:02}',5.85,'MB',LABEL)
        txt(left+23,y+1.75,d['label'],5.1,'CB',INK)
        txt(right-67,y+1.75,len(d['objects']),5.18,'M',SOFT,'r')
        txt(right-4,y+1.5,('基准' if k==1 else str(d['begin'])+'–'+str(d['end'])+'%'),4.65,'CB' if k==1 else 'MB',BLUE,'r')
        jump('u'+str(k),left,y-row/2,right-left,row)
    line(left,530,right,530,INK,.45)
    txt(left,541,'点选编号可跳到对应分组。',4.9,'CB')
    txt(left,550,'展开区间表示该组响应分解滑杆的范围。',4.5,'CN',SOFT)
    txt(left,557.6,'数字为模型中的分件数，不代表实车物料数量。',4.5,'CN',SOFT)
    done()


def tile(i,x,y,w,h):
    k,d=units[i];n=len(d['objects'])
    big=i==13
    uid='u'+str(i)
    doc.bookmarkPage(uid,fit='FitR',left=(x-1)*mm,bottom=(H-y-h-1)*mm,right=(x+w+1)*mm,top=(H-y+1)*mm)
    doc.addOutlineEntry(f"{i:02}    "+d['label'],uid,level=1,closed=False)
    txt(x+7,y+13,f'{i:02}',8.2,'MB',LABEL)
    txt(x+22,y+12.8,d['label'],7.8 if big else 6.1,'CB',max_width=w-75)
    txt(x+w-7,y+12.3,str(n)+' 件',4.75,'CN',SOFT,'r')
    jump('p1' if i in outer else 'p5',x+2,y+1,18,17)
    top=y+19;bottom=y+h-20
    _,_,s=art('Part'+str(i).zfill(2),x+w/2,(top+bottom)/2,w-15,bottom-top,w=1.03 if big else .91)
    v=f'{s:g}'
    label=k.upper().replace('.L',' / L').replace('.R',' / R')
    txt(x+7,y+h-8.6,label,4.45,'MB',SOFT,'l',.14)
    txt(x+w-7,y+h-8.6,'1 : '+v,4.5,'MB',INK,'r')
    if big:
        txt(x+w*.50,y+h-8.6,'曲轴每转过 720° 完成一轮演示',4.9,'CN',BLUE,'c')
    elif i!=1:
        a=x+w*.45;b=x+w*.75
        line(a,y+h-10,b,y+h-10,RULE,.75)
        line(a+(b-a)*d['begin']/100,y+h-10,a+(b-a)*d['end']/100,y+h-10,ACCENT,1.05)
    else:txt(x+w*.57,y+h-8.5,'固定参照',4.5,'CN',BLUE,'c')

def inventory(num,start,count):
    page(num)
    is_main=num==2
    columns=4 if is_main else 5
    a=19;b=52;width=803;height=501
    dx,dy=width/columns,height/4
    end=start+count-1
    qty=sum(len(units[k][1]['objects']) for k in range(start,end+1))
    txt(a,44.3,f'{start:02}–{end:02}',5.25,'MB',LABEL)
    txt(a+23,44.3,'点击编号返回分解图',4.75,'CN',SOFT)
    txt(420.5,44.3,f'{count} 组，共 {qty:,} 个分件',5.0,'CB',INK,'c')
    txt(822,44.3,'橙线表示该组的展开区间',4.7,'CN',SOFT,'r')
    line(a,b,a+width,b,INK,.37)
    line(a,b+height,a+width,b+height,INK,.37)
    for j in range(1,columns):
        tx=a+j*dx
        if is_main and j==2:
            line(tx,b,tx,b+dy)
            line(tx,b+3*dy,tx,b+4*dy)
        else:line(tx,b,tx,b+height)
    for j in range(1,4):
        yy=b+j*dy
        if is_main and j==2:
            line(a,yy,a+dx,yy)
            line(a+dx*3,yy,a+width,yy)
        else:line(a,yy,a+width,yy)
    cells=[(x,y) for y in range(4) for x in range(columns) if not(is_main and 0<x<3 and 0<y<3)]
    for k,(x,y) in enumerate(cells,start):
        tile(k,a+x*dx,b+y*dy,dx,dy)
    if is_main:tile(13,a+dx,b+dy,dx*2,dy*2)
    words={2:'中部各组按集合编号排列。图中央为第 13 组，含平面曲轴、八支连杆及活塞组件。',
           3:'左侧为驾驶员一侧。将本页编号加 20，可在下一页找到右侧对应组。',4:'右侧为乘员一侧。将本页编号减 20，可在上一页找到左侧对应组。'}
    txt(a,562.1,words[num],4.65,'CN',SOFT)
    txt(822,562.1,'各图独立标注投影比例',4.6,'CB',INK,'r')
    done()

index(1,'Schematic',outer,7.5)
inventory(2,1,13)
inventory(3,14,20)
inventory(4,34,20)
index(5,'FrontDrive',inside,6)
doc.save()
print('A1 x 5 /',args.pdf.name,round(args.pdf.stat().st_size/2**20,2),'MiB')

