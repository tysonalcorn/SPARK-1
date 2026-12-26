# SPDX-License-Identifier: MIT
from carrier import *
def build():
    d=read_gauge('zone')
    old=gx('pod')
    gear=read_gauge('gear')
    print('replaced',len(old),len(d.keys()&old.keys()),set(old)-set(d))
    base={k:q for k,q in d.items() if k not in old}
    w=base|gear
    low={r['id']:base[r['id']] for r in data('zone') if r['id'] in base and float(r['bounds'].split()[2])<250}
    rows=[]
    compare('gear vs lower',gear,low,rows)
    compare('driver vs lower',read_gauge('drivers'),low,rows)
    compare('station vs lower',gx('access'),low,rows)
    save('installed',rows)
    save('vehicle',[dict(id=k,bounds=ext(t)) for k,t in w.items()])
    cq.Compound.makeCompound(list(w.values())).exportBrep(str(out/'vehicle.brep'))
    near={r['id']:w[r['id']] for r in data('vehicle') if bb(tuple(map(float,r['bounds'].split())),(-90,-355,865,64,-180,994))}
    assembly('shoulder_zone',near,False)
    area={r['id']:w[r['id']] for r in data('vehicle') if bb(tuple(map(float,r['bounds'].split())),(-480,-170,913,480,170,981))}
    assembly('guard_zone',area,False)
    for k in ['tray_pair','holder_pair']:
        for suffix in ['step','brep','csv']:
            filename=k+'.'+suffix
            path='studies/g45/results/'+filename
            if path in package('G45').namelist():(out/filename).write_bytes(package('G45').read(path))
if __name__=='__main__':build()
