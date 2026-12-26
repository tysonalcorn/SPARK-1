# SPDX-License-Identifier: MIT
"""Authoritative upper for G44. The earlier S44 / L21 files stay as provenance."""
from cheek import *
PINS['SPARK-1-L22-review.zip']='9843012957d638a2fe4327ac0a73851273df9eae8c3011eb3261009ecae0e7bb'
def module(name):
    z=archive(archive(content('L22')).read(name+'.zip'))
    return {k.split('-',1)[1] if k.split('-',1)[0].isdigit() else k:q for k,q in zip(z.read('order.txt').decode().splitlines(),cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids(),strict=True)}
def body22():
    v=module('joint')
    assert len(v)==1964
    for k in v:
        if k.startswith(('bezel_arm_','bezel_bar','trim_forearm')):groups[k]=1
    updated(v)
    return v
def check():
    v=body22()
    t=module('finish')
    print(len(v),len(t),flush=True)
    h={k.split('-',1)[1] if k.split('-',1)[0].isdigit()else k for k in [r['id']for r in read(archive(content('L22')).read('centres.csv'))]}
    assert h<=set(v)
    b={k:dims(v[k])for k in h}
    print('head lower bound',min(t[2] for t in b.values()))
    g={k:q for k,q in v.items()if groups.get(k,-1)>=0}
    rows=[];pairs=[]
    def extra():
        for r in read((out/'dock.csv').read_bytes()):
            yield 'dock'+r['pose'],joints(float(r['x'])-13,float(r['z'])+30+float(r['lift']),-90,174),float(r['gap'])
        for r in read((out/'revised.csv').read_bytes()):
            if r['name'].startswith('tray'):yield 'final'+r['name'],[float(r['a']),float(r['a'])+float(r['e']),-90],float(r['name'].split('-')[-1])
    bbx={k:dims(x)for k,x in g.items()}
    for label,a,gap in list(cases())+list(extra()):
        if not a:continue
        elbow,wr=pivot(a)[1:]
        def within(i):
            zmax=[max(S.imag,elbow.imag)+50,max(elbow.imag,wr.imag)+58,wr.imag+218]
            return zmax[i]
        s=(revised_palm(gap,'usb')if label.startswith('dock') else palm(gap))|parts()
        mobile={k:move(t,0,wr,a[2])for k,t in s.items()}
        for k,x in g.items():
            i=groups[k]
            b0=bbx[k]
            R=pivot(a)[i]
            z1=max((R+(complex(X,Z)-[S,E,W][i])*ph(a[i]-[-115,10,-76][i])).imag for X in b0[0::3] for Z in b0[2::3])
            if z1>=600 and any(y[2]<=z1 and y[1]<=b0[4] and y[4]>=b0[1] for y in b.values()):
                mobile[k]=transform(k,x,a)
        tested=hits=0
        for k,w in mobile.items():
            bounds=dims(w)
            if bounds[5]<600:continue
            for j in sorted(h):
                if not bb(bounds,b[j]):continue
                vol=intersect(w,v[j]);tested+=1
                hits+=int(vol>.0001)
                pairs.append(dict(pose=label,moving=k,head=j,mm3=vol))
        rows.append(dict(pose=label,links=len(mobile),considered=len(h),narrow=tested,hits=hits))
        print(label,tested,hits,flush=True)
    save('upper',rows)
    if pairs:save('upper_hits',pairs)
if __name__=='__main__':check()
