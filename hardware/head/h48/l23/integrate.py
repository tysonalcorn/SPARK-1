"""Apply L23 to gravity cases. Growth rows are alternatives, not procurement quantities."""
from neck import *
def table(name):return list(csv.DictReader(open(name+'.csv')))
base=table('mix45/cases');e=table('allowance')
assert len(base)==360 and len(e)==8
assert Path('mix45/results/panel-delta.csv').read_bytes()==Path('mix45/add.csv').read_bytes()
def centroid(name):
 c=table(name)
 return np.array([sum(float(p['g'])for p in c)/1000]+[sum(float(p['g'])*float(p[a])for p in c)/1000 for a in 'xyz'])
change=centroid('centres')-centroid('L22-centres')
new=[]
for q in base:
 for band in ['same','geometry','schedule']:
    m=float(q['kg'])
    d=m*np.array([1]+[float(q[k]) for k in 'xyz'])+change
    if band!='same':d-=np.array([.5,0,0,470])
    if band=='schedule':
        field=q['level']+'_kg'
        for v in e:
            w=float(v[field]);d+=np.array([w,0,0,w*float(v['z'])])
            if v['group']=='thermal':
                # This replaces one lower cooling allowance with the same piece high in the structure.
                charge={'low':.05,'mid':.15,'high':.30}[q['level']]
                d-=np.array([charge,0,0,charge*600])
    w=d[0];x,y,z=d[1:]/w
    new.append({k:q[k]for k in ('model','pack','level','pose','load','prop_kg')}|dict(band=band,kg=w,x=x,y=y,z=z,excess_300_kgm=(z-300)*w/1e3,release=0))
save('integration',new)
for q in new:
 if q['model']=='OEM'and q['level']=='mid'and q['pose'] in ['park','button1371.6']and q['load']=='common':
    print(q['pack'],q['pose'],q['band'],round(q['kg'],3),round(q['z'],3),round(q['excess_300_kgm'],3))
print(len(new))
