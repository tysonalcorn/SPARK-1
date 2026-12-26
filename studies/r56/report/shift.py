"""R56. Run from report with R54 and R55 checkout roots, optionally --cad. Units mm and kg."""
import csv,sys
from pathlib import Path
from math import fsum
r=Path(sys.argv[1])/'studies/r54'
p=Path(sys.argv[2])/'studies/r55'
g=Path('../G52/studies/g52/results')
e=p/'EE52/hardware/electrical/ee52/tables'
def rows(f):
    with f.open() as h:return list(csv.DictReader(h))
def load(file):return {a['id']:a for a in rows(file)}
def xyz(file):return {k:list(map(float,q['bounds'].split())) for k,q in load(file).items()}
def m(a):return fsum(float(t['kg']) for t in a)
def moment(a):return fsum(float(t['kg'])*float(t['y']) for t in a)
def near(a,b):assert abs(a-b)<1e-4,(a,b)
L=load(r/'S49F/studies/s49/out/ledger.csv')
V=xyz(g/'vehicle.csv')
poses={t['candidate']:t for t in rows(p/'S50/studies/s50/out/poses.csv') if t['case']=='park_test' and t['unit']=='5.0'}
inc=rows(p/'L29/increment.csv')
future={a['name']:a for a in rows(e/'signed.csv') if a['variant']=='future'}
new,old,bores=(load(g/(n+'.csv')) for n in ('mass_items','removed_mass','rail_delta'))
# The native S49F receiver stubs were replaced before the study. Never subtract them twice.
revised={a['id'] for a in rows(r/'derived/drive/delta.csv') if a['file']=='retention.brep'}
assert set(old)-revised=={'Lbackup_HTH','Rbackup_HTH'} and len(old)==36
for k in old.keys()-revised:near(float(old[k]['kg']),float(L[k]['kg']))
print('Two updated vs native receiver stubs, kg difference',round(sum(float(old[k]['kg'])-float(L[k]['kg']) for k in ('Lbackup_stub','Rbackup_stub')),6))
bom=rows(g/'delta.csv')
for a,d in [('retire',old),('add',new),('change',bores)]:
    b=[t for t in bom if t['change']==a]
    ids=[k for t in b for k in t['components'].split()]
    assert sorted(ids)==sorted(d)
    near(fsum(float(t['delta_kg']) for t in b),(-1 if a=='retire' else 1)*m(d.values()))
    print(a,'BOM lots, detail IDs, signed kg',len(b),len(d),round(fsum(float(t['delta_kg']) for t in b),6))
assert not any(int(t['included_in_procurement']) for t in bom)
base=[poses['S50A-fixed']]+inc
near(m(base),float(poses['S50A-L29']['kg']))
q=base+list(future.values())+list(new.values())+list(bores.values())
kg=m(q)-m(old.values())
y=(moment(q)-moment(old.values()))/kg
pick=next(a for a in rows(g/'weights.csv') if (a['head'],a['electric'],a['kit'],a['unit'],a['case'])==('S50A-L29','52_future','two','5.0','park_test'))
near(kg,float(pick['kg']));near(y,float(pick['y']))
print('S50 fixed, L29 increment, EE52 future delta, G52 total kg, Y mm, target shift mm',*[round(a,6) for a in (m(base[:1]),m(inc),m(future.values()),kg,y,2000/kg)])
lo,hi=min(b[1] for b in V.values()),max(b[4] for b in V.values())
print('Parked Y limits mm',lo,hi)
assert len(V)==2380 and (lo,hi)==(-346.7,283)
retired={k.removeprefix('relief ') for k,t in future.items() if float(t['kg'])<0}
mods=xyz(e/'modules.csv')
assert retired<=V.keys() and len(retired)==29 and len(mods)==24
# Deliberately generous mathematical ceiling. Retain package orientation, ignore all interferences.
families=['Regulation and controller hardware','Electronic loads and mounts']
groups={}
for k,t in L.items():
    if k in V and k not in retired and t['family'] in families:
        label=next((n for n in ('E25','C24','HC','B5','AD','IO14','J24') if k.startswith(n)),'drive rack')
        groups.setdefault(label,[]).append(k)
assert sum(map(len,groups.values()))==247
limits={}
def cap(tag,mass,bounds):
    d=hi-max(b[4] for b in bounds)
    limits[tag]=mass*d/1000
    print(tag,len(bounds),round(mass,6),round(d,4),round(limits[tag],6))
print('Rigid groups, envelope counts, kg, optimistic Y travel mm, kg m')
for tag,keys in sorted(groups.items()):cap(tag,m(L[k] for k in keys),[V[k] for k in keys])
ch={a['part']:a for a in rows(r/'EE51/hardware/electrical/ee51/tables/changes.csv') if a['option']=='shared'}
for k,oldid in [('D26','D_AM'),('Uarm','D_DC24')]:
    assert oldid not in V and oldid+'ends' not in V
    near(m([ch['retire '+oldid],ch[k]]),0)
    cap(k,m([ch[k],L[oldid+'ends']]),[V[k],V[k+'_end']])
for a in 'UD':
    keys=[k for k in mods if k.startswith(a)]
    assert len(keys)==12
    cap(a+' carrier',m(future[k] for k in keys),[mods[k] for k in keys])
extra=[t for k,t in future.items() if float(t['kg'])>0 and k not in mods]
assert len(extra)==5
cap('cabinet + drive',m(extra),list(xyz(e/'rack_trial.csv').values()))
print('All grouped kg m, excluding E25 and IO14, also holding drive rack and yaw cabinet fixed',*[round(sum(v for k,v in limits.items() if k not in omit),6) for omit in ([],['E25','IO14'],['E25','IO14','drive rack','cabinet + drive'])])
pi=[k for k in groups['C24'] if k.startswith('C24_') and not k.startswith(('C24_tray','C24_washer','C24_M4'))]
assert len(pi)==23
moves=[('Pi',pi,70),('HC',groups['HC'],25),('B5',groups['B5'],50)]
s=0
for name,keys,d in moves:
    mass=m(L[k] for k in keys)
    s+=mass*d
    print('trial',name,len(keys),round(mass,6),d,round(mass*d/1000,6))
print('trial combined kg m, mm CG shift, remaining kg on a 400 mm move',round(s/1000,6),round(s/kg,5),round((2000-s)/400,4))
for t in rows(g/'rebalance.csv'):
    if t['missing']=='FR':print('G52 FR input kg m / edge mm / tilted misses',t['reallocate_kgm'],round(float(t['planar_margin']),3),t['tilted_misses'])
if '--cad' in sys.argv:
    from service import cq,conflict,box
    native=r/'native'
    index=load(native/'order.csv')
    cache={}
    def shape(k):
        f=index[k]['file']
        if f not in cache:cache[f]=cq.Shape.importBrep(str(native/f)).Solids()
        solid=cache[f][int(index[k]['solid_index'])]
        assert max(abs(a-b) for a,b in zip(box(solid),V[k]))<.001
        return solid
    # Independent final placements. No new holes, no credit for fasteners hitting a support.
    for name,keys,d in moves:
        for offset in ([0,d] if name=='Pi' else [0,d,30 if name=='HC' else 60]):
            hits=[]
            for k in keys:
                b=V[k].copy()
                b[1]+=offset;b[4]+=offset
                for j,t in V.items():
                    if j in keys or any(min(b[i+3],t[i+3])-max(b[i],t[i])<1e-5 for i in range(3)):continue
                    vol=conflict(shape(k).translate((0,offset,0)),shape(j))
                    if vol>1e-4:hits.append((j,round(vol,3)))
            print('local nominal contacts mm3',name,offset,sorted(hits))
