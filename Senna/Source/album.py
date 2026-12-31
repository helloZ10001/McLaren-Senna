"""Build the Senna illustrated guide from the project's own PNG renders.
python album.py ../ ../Rebuild/McLaren_Senna.pdf --ffmpeg ffmpeg
Uses Python 3, Pillow, ReportLab 4, FFmpeg, and the local fonts listed below.
"""
import argparse,os,subprocess,math,tempfile
from pathlib import Path
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
pr=argparse.ArgumentParser()
pr.add_argument('root',type=Path)
pr.add_argument('pdf',type=Path)
pr.add_argument('--ffmpeg',default='ffmpeg')
pr.add_argument('--cache',type=Path)
pr.add_argument('--pixels',type=int,default=3168,help='Pixel width of a full-page illustration')
pr.add_argument('--fonts',type=Path,default=Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts')
args=pr.parse_args()
if not args.cache:
    scratch=tempfile.TemporaryDirectory()
    args.cache=Path(scratch.name)
args.cache.mkdir(exist_ok=True,parents=True)
args.pdf.parent.mkdir(exist_ok=True,parents=True)
for name,file in {'CN':'Deng.ttf','CB':'Dengb.ttf','CL':'Dengl.ttf','A':'arial.ttf','B':'arialbd.ttf',
    'BI':'arialbi.ttf','N':'ARIALNB.TTF','NI':'ARIALNBI.TTF','M':'consola.ttf','MB':'consolab.ttf'}.items():
    pdfmetrics.registerFont(TTFont(name,str(args.fonts/file)))
W,H=1152,648
c=canvas.Canvas(str(args.pdf),pagesize=(W,H),pageCompression=1,invariant=1)
c.setTitle('McLaren Senna   /   P15      迈凯伦塞纳 · 三维模型图集')
c.setAuthor('Independent 3D model study')
c.setSubject('Illustrated tour of the exterior, cabin, chassis and V8 mechanism')
c.setCreator('P15   /   Model and lighting in Blender')
CODES=['#121B24','#F4F4F2','#FF671F','#A2B0BF','#354958','#BD430B','#DAE2E7','#566979','#ACB9C4']
ink,paper,hot,slate,steel,red,mist,grey,pale=CODES
white='#FFFFFF';black='#0C131A'
PAGE=0
used=set()
source={}
for d in ['Views','Detail','Orthographic','Colours']:
    for p in (args.root/d).glob('*.png'):source[p.stem]=p
def num(n):return f'{n:02d}'
def txt(x,y,s,fs=16,f='CN',color=None,side='l',t=0,check=True):
    s=str(s)
    for letter in s:
        if not pdfmetrics.getFont(f).face.charToGlyph.get(ord(letter)):
            raise ValueError(('missing glyph',letter,f,str(PAGE)))
    w=pdfmetrics.stringWidth(s,f,fs)+max(0,len(s)-1)*t
    x-=w*{'l':0,'c':.5,'r':1}[side]
    if check and (x<-.1 or x+w>W+.1 or y>H):raise ValueError(('text bounds',s,x,x+w,str(PAGE)))
    c.setFillColor(HexColor(color or fg))
    a=c.beginText(x,H-y);a.setFont(f,fs);a.setCharSpace(t);a.textOut(s);a.setCharSpace(0);c.drawText(a)
    return w
def lines(x,y,rows,size=16,f='CN',col=None,lead=28,mx=None):
    for n,s in enumerate(rows):
        length=txt(x,y+n*lead,s,size,f,col or muted)
        if mx and length>mx+.1:raise ValueError(('line width',round(length,2),mx,s))
def area(x,y,w,h,col):
    c.setFillColor(HexColor(col));c.rect(x,H-y-h,w,h,fill=1,stroke=0)
def line(x1,y1,x2,y2,col,width=.7):
    c.setLineWidth(width);c.setLineCap(0);c.setStrokeColor(HexColor(col));c.line(x1,H-y1,x2,H-y2)
def link(n,x,y,w,h):
    c.linkAbsolute('Page '+str(n),'p'+str(n),Rect=(x,H-y-h,x+w,H-y),thickness=0)
def photo(n,x,y,w,h,anchor=(.5,.5),method='cover',zoom=1):
    path=source[n]
    used.add(n)
    with Image.open(path) as im:a,b=im.size
    scale=(min if method=='fit' else max)(w/a,h/b)*zoom
    tw,th=a*scale,b*scale
    tx=x+(w-tw)*anchor[0]
    ty=y+(h-th)*anchor[1]
    info=path.stat()
    target=min(a,int(math.ceil(tw*args.pixels/W/64))*64)
    out=args.cache/(n+'-'+str(target)+'-'+str(info.st_size)+'-'+str(info.st_mtime_ns)+'.jpg')
    if not out.exists():
        subprocess.run([str(args.ffmpeg),'-hide_banner','-loglevel','error','-y','-i',str(path),
                       '-vf',f'scale={target}:-1:flags=lanczos,format=yuvj444p',
                       '-frames:v','1','-q:v','2',str(out)],check=True)
    c.saveState()
    region=c.beginPath();region.rect(x,H-y-h,w,h);c.clipPath(region,stroke=0)
    c.drawImage(str(out),tx,H-ty-th,tw,th,mask=None)
    c.restoreState()
    return (tx,ty,tw,th)
def fade(y1,y2,a,b,color=black):
    # A short gradient below type, kept off the bodywork on full-bleed plates.
    c.saveState()
    c.setFillColor(HexColor(color))
    for i in range(72):
        k=i/71
        c.setFillAlpha(a+(b-a)*k)
        c.rect(0,H-y1-(y2-y1)*(i+1)/72,W,(y2-y1)/72+.03,fill=1,stroke=0)
    c.restoreState()
def begin(title,dark=True):
    global PAGE,fg,muted,bg,rule,accent
    PAGE+=1
    name='p'+str(PAGE)
    c.bookmarkPage(name)
    c.addOutlineEntry(num(PAGE)+'   '+title,name)
    bg,fg,muted,rule,accent=(ink,paper,pale,'#35434E',hot) if dark else (paper,ink,steel,'#CBD3D8',red)
    area(0,0,W,H,bg)
def end():
    if PAGE>2:link(2,1002,8,141,54)
    c.showPage()
def heading(k,s,right='',pad=45):
    area(pad,34,30,2.6,accent)
    txt(pad+42,40,k.upper(),12,'MB',muted,'l',1.55)
    txt(pad,88,s,33,'CB',fg,'l',.65)
    if right:txt(W-pad,88,right,13,'CN',muted,'r')
    index()
def index(col=None):
    txt(W-45,41,'P15  /  '+num(PAGE),13,'MB',col or muted,'r',1.06)
def cap(x,y,number,s,sub='',w=None):
    txt(x,y,number,12,'MB',accent,'l',.45)
    n=txt(x+31,y,s,15,'CB')
    if sub:
        if w:txt(x+w,y,sub,12.5,'CN',muted,'r')
        else:txt(x+n+44,y,sub,12.5,'CN',muted)
def stamp(x,y,key,s,shade=None):
    col=shade or fg
    txt(x,y,key,12.5,'MB',accent,'l',1.4)
    txt(x,y+42,s,30,'CB',col)
def heading_overlay(name,cn,english,comment=None,upper=False):
    begin(cn)
    photo(name,0,0,W,H)
    if upper:
        stamp(44,47,english,cn)
    else:
        fade(H-102,H,0,.78)
        txt(43,H-33,cn,26,'CB',paper)
        txt(W-44,H-34,english,13,'MB',mist,'r',1.25)
    index(mist)
    if comment:txt(45,H-34,comment,15,'CN',paper)
    end()
def keyline(y,k,action):
    line(46,y-21,397,y-21,rule,.8)
    txt(46,y+6,k,17,'MB',accent)
    txt(128,y+6,action,16,'CN')
def spec(x,y,val,unit,label):
    width=txt(x,y,val,51,'N')
    if unit:txt(x+width+8,y,unit,14,'MB',muted)
    txt(x,y+26,label,14,'CN',muted)
def section_title(x,y,en,cn):
    area(x,y,29,2.8,accent)
    txt(x+41,y+6,en,12.6,'MB',muted,'l',1.3)
    txt(x,y+64,cn,35,'CB')



# 01 / Cover
begin('迈凯伦塞纳')
photo('Hero',0,0,W,H)
txt(48,61,'McLaren',25,'BI',paper,'l',-.8)
txt(42,135,'SENNA',83,'BI',white,'l',-3.2)
area(49,157,39,3,hot)
txt(99,163,'迈凯伦塞纳   /   三维模型图集',14.7,'CB',paper)
txt(1106,57,'P15    /    2018',14,'MB',mist,'r',2.1)
txt(48,608,'ROAD CAR     /     LHD',13,'MB',mist,'l',1.9)
txt(1104,608,'车型图集     01 — 26',13.2,'CN',paper,'r')
link(2,0,0,W,H)
end()

# 02 / Index
begin('目录')
section_title(47,45,'CONTENTS','从车身到曲轴')
lines(47,157,[
  '左舵公路版，按实车尺寸建模。',
  '图中所有画面都来自随附的三维工程。'
],16,'CN',muted,28,341)
photo('Elevated',428,0,724,503,(.55,.5))
for i,(p,title,sub) in enumerate([(3,'比例与车身','BODY'),(9,'驾驶舱与检修口','COCKPIT'),(13,'结构与行驶底盘','CHASSIS'),(18,'动力总成与配气','V8'),(23,'涂装与模型指南','GUIDE')]):
    y=253+66*i
    line(47,y-25,380,y-25,rule,.75)
    txt(47,y+9,num(p),22,'N',hot)
    txt(99,y+8,title,18,'CB')
    txt(380,y+7,sub,11.5,'MB',pale,'r',1.22)
    link(p,43,y-21,345,55)
txt(47,603,'点击章节可跳转，点击内页右上角的页码返回目录。',13,'CN',muted)
txt(428,556,'McLaren Senna',25,'BI',paper)
txt(428,590,'炽橙珠光漆、斜纹碳纤维与蓝色制动卡钳。',16,'CN',muted)
txt(1108,588,'P15  /  02',13,'MB',pale,'r',1)
link(3,428,0,724,503)
end()

# 03 / Scaled elevation
begin('侧面比例',False)
heading('01   /   Proportions','车身比例','左侧正投影     /     毫米')
x,y,w,h=photo('Side',45,123,1062,1062/2.52,method='fit')
s=w/5560
nose=x+w/2-2371.5*s;back=x+w/2+2371.5*s
ground=y+h/2+610*s;high=ground-1228*s;ax=nose+1214*s;bx=ax+2670*s
def dim(a,b,y,title,foot=0):
    hue=mist if y>ground else '#742906'
    hgap=pdfmetrics.stringWidth(title,'MB',17)/2+11;mi=(a+b)/2
    for x0 in (a,b):
        line(x0-4,y+5,x0+4,y-5,hue,1.45)
        if foot:line(x0,y+8,x0,foot,'#465766',.65)
    line(a,y,mi-hgap,y,hue,1.05);line(mi+hgap,y,b,y,hue,1.05)
    txt(mi,y+5.4,title,17,'MB',hue,'c')
dim(nose,back,y+40,'4743',ground-32)
dim(ax,bx,y+h-35,'2670')
for xp,z in [(ax,319),(bx,340)]:
    yp=ground-z*s
    line(xp,yp+2,xp,y+h-35,white,.88)
    line(xp-7,yp,xp+7,yp,hot,1.5);line(xp,yp-7,xp,yp+7,hot,1.5)
xv=back+32
for yy in (high,ground):
    line(xv-13,yy,xv+7,yy,steel,.8)
    line(xv-4,yy+5,xv+4,yy-5,red,1.4)
mi=(ground+high)/2
line(xv,high,xv,mi-14,red,.92);line(xv,mi+14,xv,ground,red,.92)
txt(xv,mi+5.5,'1228',16.5,'MB','#88300C','c')
txt(45,587,'轴距占车长约 56.3%。两根车轴的中心位置同时确定了轮拱、前悬和后悬。',16,'CN',steel)
txt(1107,588,'前悬  1214      /      后悬  859',15,'CB',ink,'r')
end()

# 04 / Four independent orthographic cameras
begin('车首、车尾与底板',False)
heading('01   /   Elevations','四个方向','含后视镜宽度  2153 mm')
for i,(name,caption) in enumerate([('Front','车头与双层前翼片'),('Tail','三出排气与后扩散器'),('Plan','车顶、引擎盖与尾翼'),('Under','平底板与后部导流通道')]):
    X=45+(i%2)*540;Y=119+255*(i//2)
    px,py,pw,ph=photo(name,X,Y,522,213,method='fit')
    cap(px,Y+235,num(i+1),caption)
end()

# 05 / Door envelope
heading_overlay('Open','双面角车门','01   /   DIHEDRAL DOORS',
                '双门完全打开时，整车宽度增至 2893 mm，高度增至 1817 mm。',upper=True)

# 06 / Negative spaces
begin('灯组与侧窗')
photo('Lamp',0,0,639,399)
photo('Fender',648,0,504,296)
photo('Door',648,305,504,343)
stamp(43,447,'01   /   LIGHT AND AIR','灯下的进气口')
lines(44,530,[
  '细长的灯带沿着灯罩下缘收尖。透过下方的开口，',
  '可以看到蓝色主动翼片和独立的竖向支撑。车门下半部',
  '嵌入一块透明侧窗，窗后是通往散热器的进气口。'
],16,'CN',pale,27,556)
index(white)
end()

# 07 / Rear
heading_overlay('Rear','从车尾看尾翼','01   /   REAR THREE-QUARTER',upper=True)

# 08 / Rear details
begin('尾翼与排气')
heading('01   /   Rear aero','空气制动','在展厅按 A，前翼片和尾翼会一起转动。')
photo('Brake',44,120,651,426,(.53,.48))
photo('Signature',706,120,402,205)
photo('Tips',706,336,402,210)
cap(44,578,'01','尾翼升起','可见支座与翼面之间的转轴')
cap(706,578,'02','翼端标志与三出排气')
end()

# 09 / Cockpit
heading_overlay('Cockpit','驾驶舱','02   /   COCKPIT')
# 10 / Instrument positions
begin('翻转仪表')
heading('02   /   Driver display','同一块仪表，两种视野','在部件控制中切换“仪表翻转”。')
photo('Pilot',45,125,350,396,(.49,.53))
photo('Track',406,125,350,396,(.49,.51))
photo('Tablet',767,125,340,396,(.5,.42))
for x,n,title,note in [(45,'01','公路视图','完整仪表保留挡位、车速和行车信息。'),(406,'02','赛道视图','翻转后，转速灯和车速排在方向盘上沿。'),(767,'03','中控屏幕','屏幕下方单独建有旋钮与快捷键。')]:
    cap(x,557,n,title)
    txt(x,588,note,14.5,'CN',pale)
end()

# 11 / Seat shells and switches
begin('座椅和开关')
photo('Seat',0,0,725,437,(.48,.5))
photo('Console',736,0,416,316,(.5,.48))
photo('Shifter',736,326,416,322)
stamp(44,484,'02   /   SEAT AND SWITCHGEAR','从座壳到顶置开关')
lines(45,570,['座垫、侧翼和蓝色织带沿座壳贴合。启动键与车窗开关位于车顶，',
              '换挡按键和动态设定键排在两座之间。'],16,'CN',pale,26,655)
index(white)
end()

# 12 / Service apertures
begin('四处检修与加注位置',False)
heading('02   /   Service access','四处可开启的舱盖','从展厅的“检修与加注”分区逐一开合。')
for i,(key,title,tagline) in enumerate([('FrontService','前检修舱','FrontService'),('Oil','机油加注口','OilService'),('Fuel','左侧燃油口','Fuel'),('Coolant','右侧冷却液口','Coolant')]):
    x=45+(i%2)*539;y=117+(i//2)*255
    photo(key,x,y,523,201,(.54,.46))
    cap(x,y+227,num(i+1),title)
    txt(x+523,y+227,tagline,12,'M',grey,'r',.42)
end()


# 13 / Primary exploded view
begin('按总成展开',False)
photo('Exploded',0,0,W,H,(.48,.50))
area(44,42,30,2.7,red)
txt(85,48,'03   /   ASSEMBLIES',12.5,'MB',steel,'l',1.4)
txt(43,94,'整车分解',36,'CB')
index(steel)
txt(45,611,'在展厅按 E，拖动滑杆，将 44 组部件移出装配位置。',16,'CB',ink)
end()

# 14 / Chassis and monocoque
begin('单体壳和行驶底盘',False)
heading('03   /   Monocage III','乘员舱与底盘','Blender 场景  01  /  07')
photo('Chassis',44,120,693,385,(.52,.49))
photo('Cell',746,120,361,233,(.5,.48))
photo('Running',746,362,361,143,(.6,.55))
cap(44,541,'01','行驶底盘')
cap(746,541,'02','单体壳与后副车架')
lines(44,581,[
  '移去外覆盖件后，左右门槛和座舱后隔板露出。两侧散热器位于后轮之前，排气管从发动机两侧绕向车尾。'
],15.7,'CN',steel,25,1062)
end()

# 15 / Wheel faces
begin('九辐锻造轮圈')
photo('Wheel',0,0,655,554,(.65,.5))
photo('RearWheel',664,0,488,302,(.59,.55))
photo('Lock',664,311,488,243,(.49,.5))
txt(41,607,'九辐锻造轮圈',27,'CB')
txt(648,606,'前轮   245/35 ZR19',15,'CB',pale,'r')
txt(1086,606,'后轮   315/30 ZR20',15,'CB',pale,'r')
index(white)
end()

# 16 / Front left brake corner
begin('碳陶制动盘和前悬架',False)
heading('03   /   Brakes and suspension','从卡钳看到双叉臂','Blender 场景  05  /  06')
photo('FrontBrake',45,122,378,332,(.54,.5))
photo('Monobloc',432,122,255,332,(.60,.52))
photo('RCC',696,122,411,332,(.49,.5))
cap(45,489,'01','左前制动盘')
cap(432,489,'02','六活塞前卡钳')
cap(696,489,'03','上下叉臂与减振器')
line(45,514,1107,514,rule,.7)
lines(45,551,[
  '模型中的制动盘直径为 390 mm，厚 34 mm。可透过 140 个钻孔看到盘内的通风通道。',
  '把“车轮滚动”滑杆向右拖动，制动盘跟随轮圈转动，卡钳固定在转向节上。'
],16,'CN',steel,29,1050)
end()

# 17 / Ride height
begin('赛道车高')
photo('Race',0,0,W,428,(.54,.53))
area(44,38,30,2.6,hot)
txt(87,44,'03   /   RACE',13,'MB',pale,'l',1.4)
index(mist)
photo('Lowered',575,428,577,220,(.46,.56))
txt(44,476,'赛道车高',29,'CB')
txt(44,513,'调节 Race，观察车身下沉与减振器压缩。',16,'CN',pale)
spec(44,571,'39','mm','前轴位置降低')
spec(298,571,'30','mm','后轴位置降低')
end()

# 18 / Engine
begin('M840TR 双涡轮 V8',False)
photo('Engine',0,0,780,520)
txt(46,591,'M840TR',45,'BI',ink,'l',-1.3)
txt(736,590,'V8    /    90°',16,'MB',grey,'r',1.25)
photo('Plenum',790,0,362,307,(.52,.59))
index(white)
section_title(819,352,'04   /   POWERTRAIN','双涡轮 V8')
lines(819,466,[
  '进气管在发动机上方汇合。两侧的',
  '涡轮、隔热罩和排气管沿着变速箱',
  '布置，最后连接到三个排气口。'
],15.5,'CN',steel,26,297)
txt(819,608,'Blender   /   03',12.5,'M',grey)
end()

# 19 / Castings and liners
begin('缸体、缸套和活塞')
heading('04   /   Short block','沿着缸孔看进去','Blender 场景  08')
photo('Block',45,120,509,369,(.47,.50))
photo('Bores',563,120,544,177,(.5,.58))
photo('Liner',563,306,286,183)
photo('Caps',858,306,249,183)
cap(45,524,'01','两列气缸呈 90° 夹角')
cap(563,524,'02','缸套、活塞顶与下部框架')
lines(45,572,[
  '八个缸孔从缸体网格中切出，缸套、活塞环和顶面水道各自保留几何。进入“缸体与活塞”，拖动曲轴角度，',
  '可以看到两列活塞依次上行和下行。'
],16,'CN',pale,26,1061)
end()

# 20 / Cranktrain
begin('曲柄与连杆')
photo('Crank',0,0,757,467)
photo('Rod',766,0,386,467,(.59,.5))
index(white)
section_title(44,511,'04   /   CRANKTRAIN','曲柄与连杆')
lines(306,545,['曲柄销位置由曲轴转角决定，','再按连杆长度计算每个活塞的高度。'],16,'CN',pale,27,406)
spec(796,566,'93','mm','缸径')
spec(956,566,'73.5','mm','活塞行程')
end()

# 21 / Timing drive
begin('正时链条')
heading('04   /   Timing drive','两条正时链','按 8 进入曲轴视图，暂停后可逐度查看。')
photo('Chains',45,121,555,372,(.50,.48))
photo('ChainMacro',609,121,498,372,(.51,.55))
cap(45,527,'01','四根凸轮轴')
cap(609,527,'02','单条链由 116 个链节组成')
lines(45,576,[
 '曲轴每转两圈，凸轮轴转一圈。链节沿链轮和导轨布置，在展厅中随曲轴连续移动。'
],16,'CN',pale,26,1039)
end()

# 22 / Cylinder head
begin('缸盖和气门')
photo('Head',0,0,712,332)
photo('Valves',0,341,712,307,(.5,.52))
photo('Plug',721,0,431,332,(.5,.5))
index(white)
section_title(753,376,'04   /   CYLINDER HEAD','左列缸盖')
lines(753,487,[
    '从上方可见两根凸轮轴及轴承座。',
    '翻到燃烧室一侧，每缸四个气门',
    '围绕中央火花塞排列。',
],16,'CN',pale,27,373)
txt(753,606,'Blender   /   09',12.5,'M',pale)
end()

# 23 / Finish palette
begin('六种配色',False)
heading('05   /   Finishes','六种涂装','均为模型配色，漆面与卡钳可独立调节。')
for i,(name,label) in enumerate([('Race','炽橙'),('Beauty','远海蓝'),('TrackRear','珍珠白'),
                                 ('Profile','钛银'),('Opposite','曜石黑'),('Flyby','柠檬黄绿')]):
    x=45+(i%3)*357;y=122+245*(i//3)
    photo(name,x,y,348,183,(.5,.49))
    cap(x,y+26+183,num(i+1),label)
end()

# 24 / Viewing the model
begin('浏览与导出',False)
photo('AssemblyPlan',454,0,698,423,(.5,.50))
section_title(46,48,'05   /   SHOWROOM','打开离线展厅')
lines(46,164,['双击 McLaren_Senna.html。','拖动旋转，滚轮缩放，双击聚焦。'],15.8,'CN',steel,27,380)
for y,k,key in [(262,'D  /  A','开合双门，升降翼片'),(317,'E','展开或合拢整车'),(372,'5  /  8','进入座舱或曲轴视图'),(427,'I','点选、搜索和单独查看分件'),(482,'Esc','退出当前选择'),(537,'R','恢复初始姿态')]:keyline(y,k,key)
txt(465,497,'保存当前姿态',23,'CB')
lines(465,539,[
    '点“部件控制”底部的导出按钮，可保存整车、总成或当前剖视。',
    '只取一个分件时，点选后使用识别框内的 GLB 按钮。'
],15.8,'CN',steel,26,632)
index(ink)
end()

# 25 / Provenance and model limits
begin('工程与建模依据',False)
heading('05   /   Model notes','工程与建模依据','模型单位  /  米')
photo('ExplodedRear',45,121,535,266,(.50,.48))
photo('Right',45,396,535,196,(.5,.47))
txt(624,138,'7,957',45,'N')
txt(743,138,'个命名分件',16,'CB',steel)
txt(624,176,'Blender 5.2.1 LTS    /    10 个共享场景',16,'CB')
txt(624,203,'glTF 2.0    /    6,743,679 个三角面    /    8 段动画',16,'CB')
line(624,229,1106,229,rule)
lines(624,266,[
    '外形依据公开尺寸和照片重新构造。座舱屏幕、配色、',
    '悬架硬点、铸件内部和配气时序包含示意设计。分件数',
    '按数字模型中的几何对象计算，部分对象含多枚紧固件。',
    '本模型适合观察、演示和渲染。制造、仿真和整体打印',
    '还需另行处理和验证。'
],15.6,'CN',steel,25,482)
txt(624,426,'主要资料',17,'CB')
manual='https://mclaren-web.s3.eu-west-2.amazonaws.com/files/Senna%20-%20Owner%20Manual%20-%20P15%20-%20US%20-%20English%20-%2015QA029CP%20-%2022-05-2018.pdf#page=244'
guide='https://www.carpaints.co/src/Frontend/Files/Cars/Models/OrderingGuides/mclaren-senna-product-guide-v3-march-2018_edc606ef9acfc7b52a6a583d991bad3146df7b65.pdf#page=63'
official='https://www.senna.com/en/mclaren-senna-novos-fatos-estatisticas-e-detalhes-revelados-antes-do-salao-do-automovel-de-genebra/'
for i,(title,url) in enumerate([('McLaren Senna 车主手册，第 244–245 页',manual),('2018 年 McLaren Senna 产品指南',guide),('Senna 官方技术介绍',official)]):
    y=457+i*27
    n=txt(624,y,title,14.2,'CB',red)
    txt(635+n,y,'↗',14,'CN',red)
    c.linkURL(url,(624,H-y-5,650+n,H-y+18),relative=0,thickness=0)
txt(624,562,'操作、尺寸来源与更多参考资料见 README_中文.md。',14.5,'CN',steel)
txt(624,590,'全部图像由随附模型渲染。本项目为独立三维重建。',14.5,'CN',steel)
end()

# 26 / Closing frame
begin('尾声')
photo('Speed',0,95,W,553,(.5,.5))
txt(45,65,'SENNA',42,'BI',white,'l',-1.8)
txt(242,61,'McLaren   /   P15',13.5,'MB',mist,'l',1.05)
index(white)
end()
assert PAGE==26
print('Photographs',len(used),'unused',sorted(set(source)-used),flush=True)
c.save()

