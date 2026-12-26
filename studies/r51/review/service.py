"""Independent replay of G47 tolerances and EE48 cassette constraints. Millimetres."""
import math,csv,itertools
from pathlib import Path
g=Path('../G47/studies/g47/results')
e=Path('../EE48/hardware/electrical/ee48/tables')
def rows(path):
 with path.open() as f:return list(csv.DictReader(f))
z=rows(g/'service_stack.csv')
print('nominal G47 staged',len(rows(g/'staged.csv')),sum(int(r['hits']) for r in rows(g/'staged.csv')))
def deg(q):return math.radians(float(q))
passed=[]
for r in z:
 a,b,d=(deg(r[n])for n in ('yaw','roll','pitch'))
 # Original 425 x 150 tray. Stack > 0.25 defeats rail-height screen.
 lateral=.5*(425*math.cos(a)+150*math.sin(a)-425)+float(r['shift'])
 rise=425*math.sin(b)+150*math.sin(d);stack=float(r['stack'])
 passed.append((lateral<2 and rise+stack<1.25 and stack<=.25))
 assert passed[-1]==int(r['clear'])
print('passes',sum(passed),'of',len(passed),'height-only rejects',sum(float(r['stack'])>.25 for r in z))
limits={r['id']:list(map(float,r['bounds'].split())) for r in rows(g/'loaded_D.csv')}
D={r['id']:list(map(float,r['bounds'].split())) for r in rows(e/'payload.csv')}
bed=next(list(map(float,r['bounds'].split()))for r in rows(g/'vehicle.csv')if r['id']=='D0bed')
print('supported by on-board bed while seated, receiver level drops',*[bed[5]-limits[k][5]for k in ('main49_rail','backup83_rail')])
for i in (-121,89):
 lug=D['draw'+str(i)]
 q=limits['coupling'+str(i)]
 print('coupling',i,'nominal insertion depth at transfer start',lug[4]-(q[1]+5),'in lug thickness',lug[4]-lug[1])
p=rows(e/'payload.csv');m=sum(float(q['kg'])for q in p)
f=D['floor'];u=[sum(float(q[k])*float(q['kg']) for q in p)/m for k in 'xyz']
print('tray ends',f[1],f[4],'primary rail end gap at 240',limits['main49_end'][1]-f[4]-240)
print('support disappears beyond',round(bed[4]-u[1],3),'lost-both overturning moment at 240 about y=339, gravity only',round(m*9.80665*(u[1]+240-bed[4])/1e3,3))
print('clearance of center of mass to positive X primary and backup rail centerlines',49-u[0],83-u[0])
for tilt in (0,.1,.25,.35):
 print('pitch',tilt,'full-depth rise',round((f[4]-f[1])*math.sin(deg(tilt)),4))

