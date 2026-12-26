"""Registered S30 vehicle, peer studies and two independent bay screens. Coordinates in mm."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path('../s39').resolve()))
from core import *
from collections import Counter
def bundle(q,file):
    a=cq.Compound.makeCompound(list(q.values()))
    r=io.BytesIO();a.exportBrep(r)
    with zipfile.ZipFile(D/(file+'.zip'),'w')as z:
        z.writestr(zipfile.ZipInfo('order.txt',(2026,1,1,0,0,0)),('\n'.join(q)+'\n').encode(),compress_type=8)
        z.writestr(zipfile.ZipInfo('assembly.brep',(2026,1,1,0,0,0)),r.getvalue(),compress_type=8)
    y=readorder(D/(file+'.zip'))
    assert q.keys()==y.keys()and all(np.abs(bb(v)-bb(y[k])).max()<.006 and abs(v.Volume()-y[k].Volume())<.01 for k,v in q.items())
def readorder(input):
    with zipfile.ZipFile(input)as z:
        return dict(zip(z.read('order.txt').decode().splitlines(),cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids(),strict=True))
def table(z,n):return list(csv.DictReader(io.StringIO(z.read(n).decode())))
def zsol(z,n):
    with zipfile.ZipFile(io.BytesIO(z.read(n)))as x:return cq.Shape.importBrep(io.BytesIO(x.read('assembly.brep'))).Solids()
def counts(rows):
    for st in sorted(set(r['stage'] for r in rows)):
        sel=[r for r in rows if st==r['stage']]
        print(st,len(sel),sum(r['narrow']for r in sel),sum(r['hits']for r in sel),flush=True)
def assess():
    src=Path(sys.argv[1])
    pins={'parts.csv':'a953e1f41f9327ae8f9dc97c0417ffbbfe2c22795593163bc8547ecd3f5d9a50','assembly.zip':'ea5aa8b956abfd7414cc8233b25ba882d7dbc81c5b91636df28d951291dd7ccc','SPARK-1-G42-frozen.zip':'1e492d9f4a2bb7ecded0f22fd6a6378bd213953f1cfb4bf8844682251a66c789','SPARK-1-EE42-review.zip':'37cb1b9b12420a995cb400ea2a522e9114ff5bc767fb36fd2f67aa19cf8d4a8a','SPARK-1-L20-review.zip':'0de991e3a5cac46e53a57416b94554a4f6b4e0521c21e22ebd2f90ce52ba5878'}
    assert all(h(src/n)==s for n,s in pins.items())
    save('inputs',[dict(name=n,sha256=s,release=0)for n,s in pins.items()])
    meta=read(src/'parts.csv')
    b=data(src/'assembly.zip','assembly')
    assert len(meta)==len(b)==2033
    assert max(abs(bb(q)-np.array(r['bounds_mm'].split(),float)).max()for q,r in zip(b,meta))<.02
    def k(r):return r['position']+'-'+r['id']
    all0={k(r):q for r,q in zip(meta,b)}
    m={k(r):r['module']for r in meta}
    # Compare ONLY. Drop L3 identifiers in both shell and head, keep F3 for explicit check.
    base={k(r):q for r,q in zip(meta,b)if r['revision']!='L3'}
    mounts={k(r):q for r,q in zip(meta,b)if r['revision']=='F3'}
    assert len(base)==1257 and len(mounts)==16
    neck=readorder(io.BytesIO(zipfile.ZipFile(src/'SPARK-1-L20-review.zip').read('tall-rejected.zip')))
    assert len(neck)==1225
    head={'L20-'+k:q for k,q in list(neck.items())[495:]}
    z=zipfile.ZipFile(src/'SPARK-1-G42-frozen.zip')
    A=zsol(z,'studies/g42/results/Envelope.zip')
    adapter={'G42-'+r['id']:q for r,q in zip(table(z,'studies/g42/results/adapter.csv'),A,strict=True)}
    assert len(adapter)==9
    z=zipfile.ZipFile(src/'SPARK-1-EE42-review.zip')
    dims={r['pack']:[float(r[x]) for x in ['case_l','case_w','case_h','pack_kg']]for r in table(z,'hardware/electrical/ee42/data/mass.csv') if r['pack'] in ('N40','N50','N60')}
    print(dims,flush=True)
    save('box-inputs',[dict(pack=k,L=v[0],W=v[1],H=v[2],mass=v[3],release=0)for k,v in dims.items()])
    # Distinct challenge sets. No support, installation or approval.
    future=base|head
    for key in head:m[key]='L20-upper'
    save('reference',[dict(id=k,group=m[k],bounds=txt(bb(v)),mm3=round(v.Volume(),6),release=0)for k,v in all0.items()])
    save('replacement',[dict(id=k,group=m[k],bounds=txt(bb(v)),mm3=round(v.Volume(),6),release=0)for k,v in future.items()])
    bundle(future,'replacement')
    out=[]
    for j,q in head.items():
        test(out,'L20 vs F3',j,q,mounts)
        test(out,'L20 vs body',j,q,{k:v for k,v in base.items() if k not in mounts and bb(v)[5]>780})
    counts(out);save('L20',out)
    drive={'MP400':box(-295,-279.5,0,295,279.5,411),'RB1':cyl(0,0,0,251,500)}
    # Screen protected envelope as a geometric maximum occupancy, not precise supplier solids
    bkeep={k:v for k,v in base.items()if m[k] not in ('02-carriers','03-battery')}
    out=[]
    for j,w in drive.items():
        for k,v in bkeep.items():
            if bb(v)[2]<bb(w)[5]:test(out,j,k,v,{j:w})
    counts(out);save('floor',out)
    out=[]
    for j,v in adapter.items():test(out,'G42 vs body excluding frame',j,v,{k:q for k,q in bkeep.items()if m[k]!='01-frame'})
    for p in [0,1]:
        for j,v in head.items():
            test(out,'G42 post test +'+str(p),j,v,{k:q.translate((0,0,p)) for k,q in adapter.items() if k.startswith('G42-post')})
    save('adapter',out);counts(out)
    # Bare, centred clearance and 3 mm guard. Compare unrelated cases at unchanged datums.
    batteries={};out=[]; summary=[]
    for name,(x,y,z,kg) in dims.items():
        for g in (0,3):
            for deck in ('S30','MP400','RB1'):
                h0={'S30':228,'MP400':424,'RB1':264}[deck]
                tag=f'{deck}-{name}-g{g}'
                body=box(-x/2-g,-y/2-g,h0,x/2+g,y/2+g,h0+z+2*g)
                view={k:v for k,v in (base if deck=='S30' else bkeep).items() if m[k]!='03-battery'and (deck=='S30'or m[k]!='01-frame')}
                if deck=='MP400':view|=adapter
                # Deliberately retain tray and skin. Separate upper interference from lower shell.
                hits=[]
                for j,v in view.items():
                    if bb(v)[2]>=bb(body)[5] or bb(v)[5]<=bb(body)[2]:continue
                    if not all(bb(body)[i]<bb(v)[i+3] and bb(body)[i+3]>bb(v)[i]for i in range(2)):continue
                    test(out,tag,j,v,{name:body})
                    if out[-1]['hits']:hits.append(j)
                summary.append(dict(name=tag,zmin=h0,zmax=bb(body)[5],guard=g,targets=len(view),witnesses=len(hits),groups=' '.join(k+'='+str(n)for k,n in Counter(m.get(v,'adapter')for v in hits).items()),release=0))
                if g==3:batteries[tag]=body
                print(tag,summary[-1]['groups'],flush=True)
    save('battery',out);save('bay',summary)
    writezip(drive|batteries,'mutually-exclusive-envelopes')
    save('gauge-order',[dict(id=k,bounds=txt(bb(v)),release=0)for k,v in (drive|batteries).items()])
if __name__=='__main__':assess()
