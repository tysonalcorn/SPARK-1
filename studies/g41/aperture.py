"""Clearance gauges only. No rated central cradle or hardware substitution."""
from fixture import *
src=Path(sys.argv[3])
assert h(src)=='4d9c4e8b2eb78cab5b657fd78bc69a706f3c643d47221206f41c01bbbb7291ad'
with zipfile.ZipFile(src)as z:
    keys=z.read('order.txt').decode().splitlines()
    solids=cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids()
extra=dict(zip(keys[331:],solids[331:],strict=True))
assert len(extra)==702
env=a|extra|only(f,'shear','Sx','Sy')|only(table,'T_interface')
def bounds_trial(width):
    w=width/2
    q={'under':B(-282,282,-w,w,804.9,843),'over':B(-282,282,-w,w,867,905.1),
       'tie':B(-6.35,6.35,-165,165,779.5,804.9)}
    for i in (-1,1):
        x=i*258
        q['column'+str(i)]=B(x-19.05,x+19.05,-19.05,19.05,175.3,804.9)
        q['foot'+str(i)]=B(x-24,x+24,-24,24,162.6,175.3)
        q['jaw'+str(i)]=B(*A(74,99.4,i),-w,w,843,867)
        q['Yguard'+str(i)]=B(-6.35,6.35,*A(137,162.4,i),804.9,867)
        q['end'+str(i)]=B(x-19.05,x+19.05,-w,w,843,867)
    return q
P=Log()
for w in (19.05,22,25.4,26):
    q=bounds_trial(w)
    P.check(f'static {w}',q,env|q)
    for error in (-1.,1.):
        P.check(f'error {w} {error}',move(q,y=error),env)
q=bounds_trial(19.05)
cad('CenterSpace',q)
for n in ('under','over'):
    for d in (15,55,125,170,270,390,580):
        P.check(f'slide {d}',move(only(q,n),x=d),env)
for x in (-258,-86.7,86.7,258):
    P.check('tool',{str(x):C(x,0,905.1,1005.1,10)},env)
P.finish('center')

# Lower the upper-bar ceiling and shorten the outer Y faces below the yoke seats.
G=Log()
for height in (25.4,19.05,12.7):
    q=bounds_trial(19.05)
    q['over']=B(-282,282,-9.525,9.525,867,867+height)
    for i in (-1,1):
        q['Yguard'+str(i)]=B(-6.35,6.35,*A(137,162.4,i),804.9,862.5)
    for dy,dz in [(0,0),(-1,0),(1,0),(0,-1),(0,1)]:
        G.check(f'section {height} {dy} {dz}',move(q,y=dy,z=dz),env)
    if height==25.4:
        cad('Aperture',q)
        for n in ('under','over'):
            x,y,z,X,Y,Z=bb(q[n])
            G.check('axial sweep',{n:B(x,X+580,y,Y,z,Z)},env)
        G.check('tie sweep',{'tie':B(-6.35,6.35,-165,535,778.9,804.9)},env)
        for x in (-258,-86.7,86.7,258):G.check('top bit',{str(x):C(x,0,892.4,992.4,10)},env)
G.finish('reduced')
