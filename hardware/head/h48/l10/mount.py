"""Original stationary survey mount study. World mm."""
import sys,csv,zipfile
from pathlib import Path
from math import sin,cos,radians,sqrt,pi
import numpy as np
import cadquery as cq
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'l9'))
from model import box,cx,cy,cz,one,bb,pack,staged,rows,emit,solids,hexagon
if not __debug__: raise RuntimeError('Use assertions')
L9=D.parent/'l9'
A=10.
O=(180.,0.,720.)
CEN={'F':(253.,0.,500.),'R':(-248.,0.,504.)}
DROP=['IO14_S_camheadL','IO14_S_camheadR']


def view(q):
    return q.rotate((0,0,0),(0,1,0),A).translate(O)


def world(v,origin=True):
    x,y,z=v
    c,s=cos(radians(A)),sin(radians(A))
    return np.array((c*x+s*z,y,c*z-s*x))+(np.array(O)if origin else 0)


def post(x,X,y,z,r=7,b=2):
    return cx(r,x,X,z,y).cut(cx(b,x-1,X+1,z,y))


def screw(d,l,start,axis=1):
    od,h,af,t={2.5:(4.5,2.5,2,1.1),3:(5.5,3,2.5,1.3),4:(7,4,3,2),5:(8.5,5,4,2.5)}[d]
    q=cz(d/2,0,l).fuse(cz(od/2,-h,0)).cut(hexagon(af,t+.5).translate((0,0,-h-.5)))
    if axis:q=q.rotate((0,0,0),(0,1,0),90*axis)
    return q.translate(start)


def create(original):
    data={}
    def add(k,q,m,col,line,replace='',frame='body'):
        assert k not in data
        data[k]=(one(q.clean()),m,col,line,replace,frame)
    rail=box(95,102,-134,134,648,694)
    for y in [-125,125]:
        x=72 if y>0 else 82
        for z in (658,684):
            k=f'F{y}_{z}'
            rail=rail.cut(cx(2.8,94,108,z,y))
            add(k+'nut',box(x-4.5,x-1.5,y-4.5,y+4.5,z-4.5,z+4.5).cut(cx(2.5,x-5,x,z,y)),'steel','steel','02')
            add(k+'stand',post(x,95,y,z,7,2.8),'alu','alu','03' if y>0 else '04')
            add(k+'stud',screw(5,35 if y>0 else 25,(102,y,z),-1),'steel','steel','05' if y>0 else '06')
    for y in (-95,0,95):
        w=16 if y else 44
        rail=rail.cut(box(94,108,y-w,y+w,656,686))
    front=box(166,172,-73,73,614,696).fuse(box(166,287,-37,37,495,500))
    top=box(166,188,-78,78,693,739).cut(view(box(0,45,-90,90,-50,50)))
    for s in [-1,1]:
        front=front.fuse(box(166,172,16*s-5,16*s+5,495,625))
    front=front.fuse(top).cut(box(163,191,-52,-22,612,700))
    front=front.cut(box(165,173,20,51,630,683))
    front=front.cut(view(box(-6,18,-53,-21,-53,-14.49)))
    front=front.cut(box(165,171,-37,37,699,740))
    rear_cut=box(-160,-142,-10,10,614,632)
    for y in [-63,63]:
        for z in [659,683]:
            k=f'N{y}_{z}'
            rail=rail.cut(cx(2.25,94,108,z,y))
            front=front.cut(cx(2.25,165,174,z,y))
            add(k+'post',post(102,166,y,z),'alu','alu','07')
            add(k+'in',screw(4,16,(95,y,z)),'steel','steel','08')
            add(k+'out',screw(4,16,(172,y,z),-1),'steel','steel','09')
    add('Bridge',rail,'alu','navy','01')
    cap=box(28.5,32,-76,76,-18,18)
    cam=box(0,26,-62,62,-14.5,14.5)
    for y in (-47.5,47.5):
        front=front.cut(view(cx(2.25,-28,2,0,y))).cut(view(cx(4.5,-28,-7,0,y)))
        cam=cam.cut(cx(2,-1,4,0,y))
        add('D4'+str(y),view(screw(4,10,(-7,y,0))),'steel','steel','11')
    for y in (-70,70):
        front=front.cut(view(cx(1.5,-12,1,0,y)))
        cap=cap.fuse(cx(5.5,0,29,0,y)).cut(cx(1.7,-1,33,0,y))
        add('Cap'+str(y),view(screw(3,40,(32,y,0),-1)),'steel','steel','13',frame='shutter')
    add('Cover',view(cap),'petg','orange','12','IO14_S_shutter','shutter')
    add('Depth',view(cam),'gauge','black','10','IO14_D455')
    rear=box(-172.6,-166.6,-42,42,603,687).fuse(box(-282,-166.6,-37,37,499,504))
    for s in [-1,1]:
        rear=rear.fuse(box(-172.6,-166.6,29*s-8,29*s+8,499,610))
    for i,(y,z) in enumerate([(-30,660),(-30,678),(30,660),(30,678)]):
        rear=rear.cut(cx(2.25,-173,-165,z,y))
        add('Rear'+str(i),screw(4,16,(-172.6,y,z)),'steel','steel','14','IO14_S_head'+str(i))
    for k,(u,v,w)in CEN.items():
        f=k=='F'
        plate=front if f else rear
        unit=box(u-27.8,u+27.8,-27.8,27.8,w,w+23.1).fuse(cz(27.8,w+23.1,w+41.3,u))
        for a in [-21.5,21.5]:
            for b in [-21.5,21.5]:
                x=u+a
                plate=plate.cut(cz(1.7,w-6,w+1,x,b))
                unit=unit.cut(cz(1.25,w-1,w+4,x,b))
                add(f'C{k}{a}_{b}',screw(2.5,8,(x,b,w-5),0),'steel','steel','15')
        plate=plate.cut(box(164,202,-10,10,w-6,w+16)if f else box(-197,-164,-10,10,w-6,w+22))
        if f: front=plate
        else: rear=plate
        add('Laser'+k,unit,'gauge','black','16' if f else '17','' if f else 'IO14_C1')
    front=front.cut(box(163,175,-10,10,611,637))
    front=front.cut(box(163,175,-49,-22,610,647))
    rear=rear.cut(box(-176,-165,-10,10,600,633))
    add('Front',front,'alu','navy','18')
    add('Aft',rear,'alu','navy','19','IO14_S_yoke')
    for k,q in original.items():
        if k.startswith('IO14_S_skin_'):
            target=q.cut(rear_cut)
            assert q.Volume()>target.Volume()+1
            add('Fit_'+k,target,'petg','ivory','20',k)
        if not k.startswith(('T8_U1_front','S9_dark','S9_slot','S9_lip')):continue
        s=-1 if bb(q)[1]<0 else 1
        target=q
        for z in (659,683):
            target=target.cut(cx(9,143,161,z,s*63))
        for hole in [box(143,161,-10,10,616,637),box(143,161,-53,-21,620,642)]:
            target=target.cut(hole)
        if q.Volume()-target.Volume()>1.e-3:
            assert len(target.Solids())==1,(k,len(target.Solids()))
            add('Fit_'+k,target,'petg','ivory' if k.startswith('T8') else 'navy','20',k)
    return data


def base():
    a,b=staged(L9/'cad')
    x=a|b
    with zipfile.ZipFile(D/'neck/K10.zip')as z:
        for r,q in zip(rows(D/'neck/register.csv'),solids(z,'parts'),strict=True):
            del x[r['replaces']]
            x[r['id']]=q
    return x


def read():
    original=base()
    items=rows(D/'design/change.csv')
    with zipfile.ZipFile(D/'design/L10.zip')as z:
        ids=z.read('parts.txt').decode().splitlines()
        assert ids==[r['id'] for r in items]
        fresh=dict(zip(ids,solids(z,'parts'),strict=True))
    removed=set(DROP)|{r['replaces']for r in items if r['replaces']}
    assert removed<=original.keys() and not fresh.keys()&original.keys()
    return {k:q for k,q in original.items() if k not in removed},fresh


def main():
    old=base()
    data=create(old)
    pack({k:(q,m,r)for k,(q,m,c,l,r,f)in data.items()},D/'design/L10.zip')
    records=[]
    for k,(q,m,c,l,r,f)in data.items():
        mass={'steel':7.85,'alu':2.70,'petg':1.27,'gauge':None}[m]
        records.append(dict(id=k,replaces=r,line='SN'+l,frame=f,color=c,material=m,volume_mm3=round(q.Volume(),5),
                            proxy_g='' if mass is None else round(mass*.001*q.Volume(),4),
                            old_mm3=round(old[r].Volume(),5)if r else '',bounds=' '.join('%.5f'%x for x in bb(q))))
    emit(D/'design/change.csv',records)
    print('new parts',len(records),'replaced',sum(bool(x['replaces'])for x in records),'removed',DROP,flush=True)
    print('new material proxies',sum(r['proxy_g']for r in records if r['proxy_g'] and r['line']!='SN20'))


if __name__=='__main__':main()
