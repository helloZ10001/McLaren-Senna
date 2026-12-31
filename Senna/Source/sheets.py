"""A1 vector drawings, built directly from line.cjs output.
python sheets.py ../Drawings ../Drawings/Senna_P15.pdf [--fonts FONT_DIR]
Requires ReportLab and DengXian, Arial and Consolas TrueType fonts.
"""
from pathlib import Path
import argparse, os, math, sys
from xml.etree import ElementTree as ET
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor as color
from reportlab.lib.units import mm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
parser=argparse.ArgumentParser()
parser.add_argument('folder',type=Path)
parser.add_argument('pdf',type=Path)
parser.add_argument('--fonts',type=Path,default=Path(os.getenv('WINDIR','C:/Windows'))/'Fonts')
args=parser.parse_args()
typefaces={'CN':'Deng.ttf','CB':'Dengb.ttf','B':'arialbd.ttf','BI':'arialbi.ttf','A':'arial.ttf',
           'M':'consola.ttf','MB':'consolab.ttf','NB':'ARIALNB.TTF'}
for n,f in typefaces.items():pdfmetrics.registerFont(TTFont(n,args.fonts.as_posix()+'/'+f))
W,H=841,594
INK='#122A3D';SOFT='#42586A';RULE='#BECBD2';PAPER='#FFFFFF';ACCENT='#EA5313';LABEL='#AF3907';BLUE='#01619C'
pages=[
 ('外廓与尺寸','EXTERIOR DIMENSIONS','1 / 10'),
 ('纵向剖视','LONGITUDINAL SECTIONS','1 / 10'),
 ('整车分解','EXPLODED ASSEMBLIES','MULTIPLE'),
 ('底盘与单体壳','CHASSIS AND MONOCOQUE','MULTIPLE'),
 ('轮组与制动','WHEEL AND BRAKE','MULTIPLE'),
 ('双涡轮增压 V8','V8 POWERTRAIN','MULTIPLE')]
args.pdf.parent.mkdir(exist_ok=True,parents=True)
c=canvas.Canvas(str(args.pdf),pagesize=(W*mm,H*mm),pageCompression=1,invariant=1)
c.setTitle('McLaren Senna  /  P15     车型图册与剖视图纸     A1')
c.setAuthor('P15  /  Independent model study')
c.setSubject('McLaren Senna road car. Orthographic projections and study sections of the 3D model.')
def txt(x,y,s,size=5,font='CN',col=INK,align='l',track=0):
    s=str(s)
    for a in s:
        if not pdfmetrics.getFont(font).face.charToGlyph.get(ord(a)):
            raise ValueError('Missing glyph %r in %s'%(a,font))
    span=pdfmetrics.stringWidth(s,font,size)+track*max(0,len(s)-1)
    x-=span*{'l':0,'c':.5,'r':1}.get(align,0)
    if x<.5 or x+span>W-.5:raise ValueError(s+' overflow')
    c.setFillColor(color(col))
    t=c.beginText(x,H-y);t.setFont(font,size);t.setCharSpace(track);t.textOut(s);t.setCharSpace(0);c.drawText(t)
    return span
def line(x1,y1,x2,y2,ink=RULE,weight=.26,dash=None):
    c.setStrokeColor(color(ink));c.setLineWidth(weight)
    if dash:c.setDash(dash)
    c.line(x1,H-y1,x2,H-y2)
    if dash:c.setDash([])
def rect(x,y,w,h,ink):
    c.setFillColor(color(ink));c.rect(x,H-y-h,w,h,fill=1,stroke=0)
def circle(x,y,r,ink):
    c.setFillColor(color(ink));c.circle(x,H-y,r,fill=1,stroke=0)
def pointer(x,y,ux,uy,col=ACCENT):
    p=c.beginPath();p.moveTo(x,H-y)
    for d in (1,-1):
        p.lineTo(x+ux*3.35+uy*d*.68,H-(y+uy*3.35-ux*d*.68))
    p.close();c.setFillColor(color(col));c.drawPath(p,fill=1,stroke=0)
def datum(a,b,y,s,ys=None):
    if ys:
        for x,y0 in zip((a,b),ys):
            sign=1 if y>y0 else -1
            line(x,y0+sign*.9,x,y+sign*2.1,SOFT,.19)
    line(a,y,b,y,ACCENT,.28);pointer(a,y,1,0);pointer(b,y,-1,0)
    mid=(a+b)*.5
    w=4+pdfmetrics.stringWidth(str(s),'MB',5.6)
    rect(mid-w/2,y-3.5,w,7,PAPER)
    txt(mid,y+1.85,s,5.6,'MB',LABEL,'c')
def vertical(x,a,b,s,xs):
    for y,ex in zip((a,b),xs):
        sign=1 if x>ex else -1
        line(ex+sign*.95,y,x+sign*2.1,y,SOFT,.19)
    line(x,a,x,b,ACCENT,.28);pointer(x,a,0,1);pointer(x,b,0,-1)
    o=(a+b)*.5
    w=4+pdfmetrics.stringWidth(str(s),'MB',5.6)
    c.saveState();c.translate(x,H-o);c.rotate(90)
    rect(-w/2,H-3.5,w,7,PAPER)
    c.setFillColor(color(LABEL));c.setFont('MB',5.6);c.drawCentredString(0,-1.85,str(s))
    c.restoreState()
def register(x,y,r=7):
    for ux,uy in ((1,0),(0,1)):
        line(x-ux*r,y-uy*r,x+ux*r,y+uy*r,ACCENT,.24)
    circle(x,y,.62,ACCENT)
def tag(x,y,num,s,scale='',tiny=False):
    txt(x,y,str(num),4.3 if tiny else 5.2,'MB',LABEL)
    line(x+9,y-4.1,x+9,y+1,ACCENT,.55)
    w=txt(x+12,y,s,4.6 if tiny else 6,'CB')
    if scale:txt(x+17+w,y,scale,4.35,'M',SOFT)
def header(num):
    title,sub,scale=pages[num-1]
    name='sheet'+str(num)
    c.bookmarkPage(name);c.addOutlineEntry('%02d   %s'%(num,title),name,level=0,closed=False)
    c.saveState();c.scale(mm,mm)
    c.setLineJoin(1);c.setLineCap(1)
    txt(19,24,'SENNA',12.2,'BI',INK,'l',-.38)
    txt(71,23.6,'P15',6,'MB',LABEL,'l',.62)
    line(93,14,93,26,INK,.44)
    txt(101,23.3,'McLaren   /   2018   /   LHD',4.6,'MB',SOFT,'l',.2)
    txt(423,23.8,title,9,'CB',INK,'c',.3)
    txt(773,23.1,sub,4.7,'MB',SOFT,'r',.45)
    txt(822,24.3,'%02d'%num,12,'NB',INK,'r')
    line(19,32,822,32,INK,.48);line(19,32,88,32,ACCENT,1.3)
    for x in (19,219.75,420.5,621.25,822):
        line(x,30.4,x,33.6,INK,.34)
        line(x,567.9,x,571.1,INK,.34)
    line(19,569.5,822,569.5,INK,.42)
    txt(19,581,'模型投影视图，尺寸单位为毫米。隐藏结构与运动关系含推定，仅供造型与装配观察。',4.3,'CN',SOFT)
    txt(415,581,'A1     /     841 × 594 mm',4.1,'M',SOFT,'c')
    txt(620,581,'SCALE  '+scale,4.1,'MB',SOFT,'c')
    txt(822,581,'P15   /   DRAWING   %02d  OF  06'%num,4.55,'MB',INK,'r',.17)
def done():
    c.restoreState();c.showPage()
def leader(x,y,x2,y2,s,side='l',mark='',dy=0):
    sign=1 if side=='l' else -1
    dest=x2-sign*3
    line(x,y,dest-sign*8,y2,BLUE,.28)
    line(dest-sign*8,y2,dest,y2,BLUE,.28)
    circle(x,y,1.32,PAPER);circle(x,y,.87,BLUE)
    if mark:
        txt(x2,y2-1.3+dy,mark,3.95,'MB',LABEL,side)
        txt(x2,y2+4.4+dy,s,5.0,'CB',INK,side)
    else:txt(x2,y2+1.68+dy,s,4.9,'CB',INK,side)
def drawing(n,cx,cy,scale,rotation=0,strength=1.0):
    p=args.folder/(n+'.svg')
    root=ET.parse(p).getroot()
    width=float(root.get('width')[:-2]);height=float(root.get('height')[:-2])
    wid=width/scale;hei=height/scale
    sw=wid/5000
    c.saveState();c.translate(cx,H-cy);c.rotate(rotation)
    c.translate(-wid*.5,hei*.5);c.scale(sw,-sw)
    c.setLineCap(1);c.setLineJoin(1)
    weights={'through-glass':.10, 'crease':.128,'edge':.185,'outline':.40,'section':.54}
    for layer in root.findall('{*}path'):
        name=layer.get('id')
        c.setLineWidth(strength*weights[name]/sw);c.setStrokeColor(color(layer.get('stroke')))
        out=[]
        for line in layer.get('d').split('M')[1:]:
            cmds=line.split('L')
            out.append(cmds[0]+' m '+' '.join(q+' l' for q in cmds[1:]))
            if len(out)>=400:c._code.append(' '.join(out)+' S');out=[]
        if out:c._code.append(' '.join(out)+' S')
    c.restoreState()
    return wid,hei
def marker(x,y,label):
    circle(x,y,4.7,BLUE)
    txt(x,y+1.7,label,5.2,'MB',PAPER,'c')
def note(x,y,tagline,rows):
    txt(x,y,tagline,6,'CB')
    for j,s in enumerate(rows):txt(x,y+9.5+j*7.3,s,4.8,'CN',SOFT)


# Plate 1. All projections share a common orthographic scale. In this sheet
# X=0 is the nose and Y=0 the centreline. Heights refer to the contact plane.
header(1)
x0=28.85;cx=266;front=x0+121.4;rear=front+267;end=x0+474.3
e=671.;h=177.8
drawing('Side',cx,116.4,10)
drawing('Front',e,116.4,10)
drawing('Plan',cx,316.15,10)
drawing('Open',e,316.15,10)
drawing('Right',cx,499.4,10)
drawing('Tail',e,499.4,10)
tag(28,60,'L','左侧',tiny=True)
tag(543,60,'F','车头',tiny=True)
tag(28,212,'T','俯视',tiny=True)
tag(534,220,'D','双门开启',tiny=True)
tag(115,444,'R','右侧',tiny=True)
tag(539,444,'B','车尾',tiny=True)
datum(x0,end,43.7,'4743',(161,166))
vertical(518,55,h,'1228',(491,438))
line(x0-3,h,end+2,h,SOFT,.2)
register(front,h-31.9);register(rear,h-33.9)
for x,y in [(x0,h-9),(front,h-33),(rear,h-35),(end,h-10)]:line(x,y,x,191,SOFT,.18,[3,1,1,1])
for x,y,s in ((x0,front,'1214'),(front,rear,'2670'),(rear,end,'859')):datum(x,y,188.5,s)
datum(e-107.65,e+107.65,188.5,'2153',(98,98))
txt(e,199.1,'含后视镜',4.45,'CB',SOFT,'c')
datum(e-144.65,e+144.65,419.5,'2893',(275,275))
vertical(824,225.3,407,'1817',(748,749))
for xx in (front,rear):
    line(xx,214,xx,417.5,SOFT,.18,[6,1.5,.5,1.5])
line(x0-4,316.15,end+4,316.15,SOFT,.18,[6,1.5,.5,1.5])
for x,y in ((front,82.7),(rear,80.9)):
    for side in (-1,1):register(x,316.15+side*y,4.5)
txt(513,322,'CL',3.7,'MB',SOFT,'r')
line(26,560.8,505,560.8,SOFT,.2)
line(561,560.8,781,560.8,SOFT,.2)
done()

# Plate 2. Show the exact location of each cut in the plan on the right.
header(2)
tag(25,58,'AA','通过驾驶员一侧的方向盘中心','Y = -356 mm')
tag(25,318,'BB','通过车辆纵向中心线','Y = 0 mm')
for y in [179,439]:
    line(35,y+61.4,519,y+61.4,SOFT,.18)
    line(35,y-18,519,y-18,RULE,.17,[7,2,1,2])
drawing('Section',277,179,10,strength=1.14)
drawing('Centre',277,439,10,strength=1.14)
drawing('Plan',682,300,10,rotation=-90)
for x,letter in [(646.4,'A'),(682,'B')]:
    line(x,58,x,542,BLUE,.43,[7.2,1.2,1,1.2])
    marker(x,52,letter);marker(x,548,letter)
    for y in [60.5,539.5]:
        line(x-11,y,x+2,y,BLUE,.43);pointer(x+2,y,-1,0,BLUE)
def cutpoint(x,y,which=0):
    return 27+500*x/777,179+260*which-75+500*y/777
for x,y,X2,Y2,s in [(120,144,67,120,'前部冷却器'),(329,107,186,90,'转向柱'),(422,115,354,94,'桶形座椅'),(666,78,491,98,'尾翼支架'),
                      (175,160,110,266,'前副车架'),(378,170,246,273,'碳纤维座壳'),(457,185,355,265,'后隔板'),(625,159,475,265,'传动机构')]:
    leader(*cutpoint(x,y),X2,Y2,s)
for x,y,X2,Y2,s in [(98,168,67,385,'车头导流通道'),(205,94,133,357,'风挡下缘'),(391,34,257,351,'车顶进气道'),
                     (533,92,396,354,'进气稳压腔'),(702,149,486,388,'尾部格栅'),(294,173,185,534,'座舱底板'),(518,156,385,534,'曲轴区'),(678,189,482,532,'后扩散器')]:
    leader(*cutpoint(x,y,1),X2,Y2,s)
line(25,286,527,286,RULE,.22)
line(552,43,552,557,RULE,.25)
line(25,554,39,554,ACCENT,.94)
txt(42,555.7,'橙线表示切平面与网格的交线',4.8,'CN',SOFT)
line(166,554,180,554,BLUE,.44,[4,1.2,1,1.2])
txt(183,555.7,'俯视图的蓝线指示切面位置和观察方向',4.8,'CN',SOFT)
done()


header(3)
drawing('Overview',119,96,28,strength=1.10)
tag(27,154,'01','装配状态','1 / 28')
tag(249,57,'02','按总成展开','1 / 12')
txt(249,69,'各分件沿主控 Explode 的路径分开，图中保留装配时的朝向。',4.9,'CN',SOFT)
txt(249,78,'沿滑杆回到零位即可合拢。图中间距只用于展示。',4.9,'CN',SOFT)
drawing('Spread',420.5,312.5,12,strength=1.12)
def label(sx,sy,x,y,text,lr,code):
    leader(420.5+(sx-422.5)*10/12,312.5+(sy-257.5)*10/12,x,y,text,lr,code)
label(94,358,70,333,'车头与前翼片','r','01')
label(265,351,203,494,'侧置散热器','r','02')
label(261,173,200,176,'右门与后视镜','r','03')
label(349,162,299,125,'前风挡','r','04')
label(328,246,192,259,'仪表台','r','05')
label(463,128,436,126,'车顶与侧窗框架','r','06')
label(561,217,561,152,'双涡轮增压 V8','l','07')
label(738,55,629,79,'主动尾翼','r','08')
label(764,209,780,217,'尾部外壳','l','09')
label(528,320,755,378,'左侧车门','l','10')
label(645,396,717,475,'左后轮组','l','11')
label(486,390,535,499,'车底护板','l','12')
label(365,414,326,504,'左前制动盘','r','13')
label(421,453,470,540,'前轮圈与轮胎','l','14')
done()

def fourup(x=420.5):
    line(x,47,x,553,RULE,.26)
    line(19,300,822,300,RULE,.26)
    circle(x,300,1.25,ACCENT)
header(4)
fourup(518)
tag(25,54,'01','行驶底盘','1 / 10')
tag(534,54,'02','碳纤维单体壳','1 / 8')
tag(25,322,'03','底部视图','1 / 10')
tag(534,322,'04','左前悬架','1 / 3')
drawing('Chassis',256,173,10,strength=1.04)
drawing('Tub',671,173,8,strength=1.10)
drawing('Underside',266,441,10,strength=1.24)
drawing('Suspension',671,441,3,strength=1.18)
txt(25,288,'前后副车架、双叉臂和冷却器围绕乘员舱布置。后轴附近保留动力总成与排气管路。',4.6,'CN',SOFT)
txt(534,288,'单体壳由座舱底板、门槛梁、隔板与上部框架围成。',4.6,'CN',SOFT)
txt(25,558,'从车底向上看，车头朝左。前缘、平底板与车尾扩散器依次展开。',4.6,'CN',SOFT)
txt(534,558,'调节 Race 可同时观察上下叉臂、转向拉杆与减振器的动作。',4.6,'CN',SOFT)
done()

header(5)
line(401,44,401,557,RULE,.28);line(417,300,822,300,RULE,.28)
tag(25,55,'01','左前轮','1 / 2')
drawing('Wheel',207,257,2,strength=1.12)
register(207,259,11)
tag(424,55,'02','制动盘与卡钳','1 / 2')
drawing('Caliper',531,177,2,strength=1.2)
tag(424,321,'03','轮组分解','1 / 3.5')
drawing('WheelSet',619,440,3.5,strength=1.21)
txt(35,463,'245/35 ZR19',12.6,'NB',INK,'l',.24)
txt(35,476,'前轮胎侧标记',4.9,'CN',SOFT)
txt(223,463,'315/30 ZR20',12.6,'NB',INK,'l',.24)
txt(223,476,'后轮胎侧标记',4.9,'CN',SOFT)
line(35,491,373,491,RULE,.25)
note(35,509,'九辐锻造轮圈',[
    '轮胎、轮圈、制动盘和卡钳各自保留安装位置。滚动车轮时，轮圈与制动盘一起转动，卡钳留在转向节上。',
    '在展厅选“左前轮组”后拖动分解滑杆，可分开观察中心锁、辐条背面和制动盘内侧。'])
txt(665,115,'390 × 34',15.5,'NB',INK,'l',.32)
txt(665,127,'模型中的制动盘直径与厚度',5.2,'CN',SOFT)
line(665,141,814,141,RULE,.29)
txt(665,161,'140',12,'NB',LABEL)
txt(698,161,'个贯通孔',5.2,'CB')
txt(665,181,'77',12,'NB',LABEL)
txt(698,181,'片盘内通风叶片',5.2,'CB')
txt(665,201,'6',12,'NB',LABEL)
txt(698,201,'个前卡钳活塞腔',5.2,'CB')
txt(665,225,'孔阵和通风叶片按此三维模型计数。',4.4,'CN',SOFT)
txt(665,233,'孔位与内部几何采用示意布置。',4.4,'CN',SOFT)
txt(508,555,'轮胎',4.8,'CB',INK,'c');txt(617,555,'锻造轮圈',4.8,'CB',INK,'c')
txt(708,555,'碳陶制动盘',4.8,'CB',INK,'c');txt(782,555,'卡钳',4.8,'CB',INK,'c')
done()

header(6)
fourup()
tag(25,54,'01','动力总成','1 / 5')
tag(438,54,'02','曲柄连杆与正时传动','1 / 2.5')
tag(25,322,'03','缸体与活塞','1 / 3.2')
tag(438,322,'04','沿左列第二个缸孔中心横剖','1 / 4')
drawing('V8',218,173,5,strength=1.06)
drawing('Timing',622,173,2.5,strength=1.12)
drawing('Bore',218,440,3.2,strength=1.09)
drawing('Cylinder',622,440,4,strength=1.22)
txt(25,291,'双涡轮、进排气管路、隔热罩和变速箱共同组成后部总成。',4.65,'CN',SOFT)
txt(438,291,'曲轴转过 720°，四根凸轮轴各转一圈，带动 32 个气门。',4.65,'CN',SOFT)
txt(25,560,'两列气缸的夹角为 90°。模型采用 93 mm 缸径和 73.5 mm 活塞行程。',4.65,'CN',SOFT)
line(438,558,452,558,ACCENT,.85)
txt(457,560,'从车头向后看。切平面距车鼻 3173.5 mm，橙线为切面交线。',4.65,'CN',SOFT)
done()
c.save()
print(args.pdf)

