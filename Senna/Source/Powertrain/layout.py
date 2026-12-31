"""Anatomical groups for an engine study. Values are world millimetres.

These offsets describe a visual arrangement, not an engine repair sequence.
Heading names, the common pivot hierarchy and the numbers of pieces are
checked against the full car. Exporters import only the generated JSON file.
"""
from pathlib import Path
import csv, json, re, argparse
here=Path(__file__).resolve().parent

def load_parts(csv_file):
    with csv_file.open(encoding='utf-8-sig',newline='') as f:
        return {r[1]:r for r in list(csv.reader(f))[1:] if r[0] in ('动力总成','发动机内构')}

def category(r):
    name=r[1];fam,_,tag=name.partition('  |  ')
    x,y,z=map(float,r[6:9]);bank='.L' if y<0 else '.R'
    # Some object names have numeric suffixes, and some fittings cross Y=0.
    if m:=re.search(r'\.([LR])(?:\.\d+)?$',name):bank='.'+m.group(1)
    if fam in ('Timing','Drive'):return 'chain'+r[2][-2:]
    if fam in ('Piston','Rod','Crank'):return 'rotor'
    if fam=='DOHC':return 'cams'+'.'+r[2][-1]
    if fam=='Valve':return 'valves'+'.'+r[2][-1]
    if fam=='Cam saddle':return 'caps'+bank
    if fam=='Plug':return 'plugs'+bank
    if fam=='Liner':return 'liners'+bank
    if fam=='Girdle':return 'ladder'
    if fam=='Sump':return 'pump' if not tag.startswith('tie') else 'sump'
    if fam=='Bearing':
        if tag.startswith(('nose oil','rear oil','saddle')):return 'case'
        return 'bearing'
    if fam=='Casting':
        if tag.startswith(('girdle','machined rail')) and z<256:return 'ladder'
        return 'case'
    if fam in ('Block','Cylinder'):return 'case'
    if fam=='Head':
        if tag.startswith('cover'):return 'cover'+bank
        if tag.startswith('tie rod'):return 'stud'+bank
        if tag.startswith(('twelve point','stud washer')):return 'nuts'+bank
        return 'heads'+bank
    if fam=='M840TR':
        if tag.startswith(('lower girdle',)):return 'ladder'
        if tag.startswith(('dry sump','sump gasket')):return 'sump'
        if tag.startswith(('Water jacket','crankcase')):return 'case'
        if tag.startswith(('Cam cover','Cover gasket','Ignition channel','cam tunnel','keeper')):return 'cover'+bank
        if tag.startswith('Head gasket'):return 'seal'+bank
        if tag.startswith(('Cylinder head','Exhaust flange','exhaust studs')):return 'heads'+bank
    if fam in ('Cover','Service'):return 'cover'+bank
    if fam in ('Ignition','Harness'):return 'coils'+bank
    if fam=='Injection':return 'fuel'+bank
    if fam=='Alternator':return 'alternator'
    if fam=='Auxiliary':return 'belt'
    if fam=='Engine':return ('mount' if tag.startswith('mount') else 'coils')+bank
    if fam=='SSG':return 'box'
    if fam=='Header' and tag.startswith('flange screws'):return 'guards'+bank
    if fam in ('Turbo','Header'):return ('turbo' if fam=='Turbo' else 'headers')+bank
    if fam=='Thermal':
        if tag.startswith(('bulkhead','welt','stud')):return 'firewall'
        return 'guards'+bank
    if fam=='Lambda':return 'pipes'+bank
    if fam=='Exhaust':
        if r[2].startswith('V8  |  7-speed') or tag.startswith(('band','retainer','riser','silencer')):return 'tail'
        return 'pipes'+bank
    if fam=='Throttle':return 'air'+bank
    if fam=='Runner':return 'intake'
    if fam=='Coolant':return 'intake'
    if fam=='Charge':return 'charge'+bank
    if fam=='Induction':
        if tag.startswith(('carbon plenum','plenum','silver','capacity')):return 'plenum'
        if tag.startswith('runner'):return 'intake'
        if tag.startswith(('air line','line coupling','rail')):return 'charge'+bank
        return 'air'+bank
    if fam=='Hose':
        # The clamp and screw have generic names. Identify the mating
        # ferrule by the original plumbing assembly and its local station.
        if 'plumbing' in r[2]:
            if abs(y)>547:return 'charge'+bank
            if x>3700:return 'pipes'+bank
            return 'air'+bank
        if z>500:return 'charge'+bank
        if x>3550:return 'pipes'+bank
        return 'turbo'+bank
    raise KeyError(name)


def schedule():
    book={}
    def add(slot,label,x,y,z,on,off):
        book[slot]={'label':label,'offset':[x,y,z],'begin':on,'end':off,'objects':[]}
    # Ancillaries and the inlet housing leave the core visible.
    add('case','缸体',0,0,0,0,100)
    add('box','七速变速箱',799,0,-263,6,41)
    add('tail','消声器与排气尾管',861,0,500,0,35)
    add('plenum','碳纤维进气箱',0,0,1084,1,35)
    add('intake','进气歧管与水管',0,0,742,16,49)
    add('firewall','后舱隔热板',-824,0,890,0,31)
    add('alternator','发电机',-1010,236,-192,1,41)
    add('belt','附件皮带与轮系',-871,0,0,9,41)
    add('sump','干式油底壳',0,0,-1016,18,53)
    add('pump','机油回收管与滤网',0,0,-846,29,60)
    add('ladder','下座架',0,0,-678,41,74)
    add('bearing','主轴承盖',0,0,-607,54,88)
    add('rotor','曲轴连杆与活塞',0,0,-392,68,100)
    for s,side,prefix in ((-1,'.L','左'),(1,'.R','右')):
        def both(key,label,x,y,z,on,off):
            add(key+side,prefix+label,x,s*y,z,on,off)
        both('guards','隔热罩',0,1480,23,0,32)
        both('turbo','涡轮增压器',14,1065,-81,10,43)
        both('headers','排气歧管',0,709,0,23,51)
        both('charge','增压管线',-698,1114,689,2,34)
        both('air','进气管与节气门',1024,1091,847,2,39)
        both('pipes','排气管与传感器',659,829,94,4,37)
        both('mount','支承臂',0,523,-232,14,48)
        both('fuel','燃油分配管',40,203,451,19,54)
        both('chain','正时链条与链轮',-483,624,-257,33,72)
        both('coils','点火线圈与线束',0,1260,1236,21,54)
        both('cover','气门室盖',0,956,945,30,64)
        both('caps','凸轮轴盖',0,817,817,38,66)
        both('cams','进排气凸轮轴',0,714,714,43,72)
        both('valves','气门组',0,562,562,50,79)
        both('plugs','火花塞',0,671,490,44,75)
        both('heads','气缸盖',0,418,418,55,85)
        both('nuts','缸盖锁紧螺母',0,759,564,32,64)
        both('seal','气缸垫',0,328,328,63,89)
        both('stud','缸盖螺柱',0,81,81,74,99)
        both('liners','缸套',0,211,211,70,98)
    return book

def layout(parts):
    book=schedule()
    for row in parts.values():book[category(row)]['objects'].append(row[1])
    for key,d in book.items():
        assert 0<=d['begin']<d['end']<=100 and d['objects'],key
        d['objects'].sort()
        # Place a useful editing pivot at each assembled group's centre.
        # Coordinates in the inventory run from the tip of the car.
        rows=[parts[n] for n in d['objects']]
        d['origin']=[]
        for i,axis in enumerate((3241.,0.,349.)):
            lo=min(float(r[6+i])-.5*float(r[9+i]) for r in rows)
            hi=max(float(r[6+i])+.5*float(r[9+i]) for r in rows)
            d['origin'].append(round((lo+hi)*.5-axis,3))
    assert sum(len(t['objects']) for t in book.values())==len(parts)
    return book

def factor(d,t):
    q=max(0.,min(1.,(t*100.-d['begin'])/(d['end']-d['begin'])))
    return q*q*(3.-2.*q)

def write(parts,book,out):
    data=json.dumps(book,ensure_ascii=False,separators=(',',':'))
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(data+'\n',encoding='utf8')
    print('Mapped',len(parts),'parts to',len(book),'groups')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--parts',type=Path,default=here.parent.parent/'Parts.csv')
    parser.add_argument('--out',type=Path,default=here/'groups.json')
    args=parser.parse_args()
    p=load_parts(args.parts)
    write(p,layout(p),args.out)

