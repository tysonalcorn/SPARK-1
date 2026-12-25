"""G36 integration. No changes to the reviewed body or to L11 optics."""
from stay import *
import sight
import sensors as S

def run(src,ref,g):
    p,b,_,_,old,_=study(src,ref)
    changes,meta,tools,slots=S.bracket(p)
    emit(OUT/'register.csv',list(meta.values()))
    mount.pack(changes,OUT/'mounts.zip')
    p,b,d=S.merged(p,b)
    p,h=parked(p)
    assert len(p)==2246
    hashcheck(g/'station.zip','9687a0fd7013e5dfc8810e7debcb95ece929941226e51b1bd293c5a248bbbb35')
    hashcheck(g/'hardware.csv','0a30a7fb04e60d95c316c77b83b2c051cdc444a4c569a870c570891429443ad9')
    with zipfile.ZipFile(g/'station.zip')as z:
        def variant(name):
            seq=[r['id']for r in csv.DictReader(z.read('station.csv').decode().splitlines())if r['view']==name]
            return dict(zip(seq,solids(z,name),strict=True))
        at,landed,lost=map(variant,['at_dock','captured','core_loss'])
    hw=rows(g/'hardware.csv')
    vehicle={r['id']:at[r['id']] for r in hw if r['scope']=='vehicle'}
    dock={r['id']:at[r['id']]for r in hw if r['scope']not in ('vehicle','park')}
    p.update(vehicle)
    assert len(p)==2256
    def omit(k):
        return k.startswith(('fork','wheelbolt'))or(k.startswith('G25_')and k.split('_')[-1]in
             ['tire','cap','rear','face','pilot','port0','port1'])
    drive={f'{zone}_{s}':cq.Solid.makeCylinder(d/2,hi-lo,(-8,s*lo,60),(0,s,0))
      for zone,d,lo,hi in [('tire',120,226.5,261.5),('body',92,137.5,226.5),('tail',92,107.5,137.5)]for s in (-1,1)}
    fleet={k:v for k,v in p.items()if not omit(k)}|drive
    assert len(fleet)==2228
    b.update({k:bb(v)for k,v in (vehicle|h|drive).items()})
    panel=[]
    for k in ['L','R']:
        fascia=fleet['D14_'+k+'_fascia']
        for j,q in d.items():
            if j.startswith('J11_F'+k):
                panel.append(dict(id=j,clearance=round(q.distance(fascia),5),old_interference=round(overlap(q.translate((-20,0,0)),fascia),6) if 'rail'not in j and len(j)>6 else ''))
    emit(OUT/'fascia.csv',panel)
    scene=Scene(fleet,b)
    tests=[]
    for name,pool in [('rigid',d),('tool',tools),('wires',slots)]:
        for key,q in pool.items():
            hits=scene.check(q,{key})
            tests.append(dict(kind=name,id=key,hits=len(hits),parts=' '.join(sorted(hits)),mm3=round(sum(hits.values()),5)))
            if hits:print(name,key,hits)
    emit(OUT/'pods.csv',tests)
    changes={k:fleet[k]for k in (old|set(d)|set(h))if k in fleet}
    scene=Scene(changes,b)
    records=[]
    for name,batch in [('installed',vehicle),('dock',dock),('captured',landed),('core_loss',lost),('drive',drive)]:
        for k,v in batch.items():
            hits=scene.check(v,{k})
            nearby=scene.candidates(v,20)
            dist,mate=min([(v.distance(changes[i]),i)for i in nearby if i!=k]+[(20,'>=20')])
            records.append(dict(state=name,key=k,pairs=len(changes)-int(k in changes),hits=len(hits),
                        mm3=round(sum(hits.values()),6),keys=' '.join(sorted(hits)),gap_capped_mm=round(dist,5),mate=mate))
        section=[r for r in records if r['state']==name]
        print(name,len(batch),sum(i['hits']for i in section),min(i['gap_capped_mm']for i in section))
    emit(OUT/'body.csv',records)
    head_and_body=Scene(fleet,b)
    check=[dict(id=k,hits=' '.join(sorted(head_and_body.check(q,{k}))))for k,q in h.items()]
    emit(OUT/'fleet.csv',check)
    print('head hits',[r for r in check if r['hits']])
    sight.Q=OUT
    sight.stations=S.stations
    base={k:q for k,q in fleet.items()if k!='H9_GL_guard_PC'and not(k.startswith('G25_')and k.endswith('_tool'))}
    import coverage12 as coverage
    coverage.floors(optic.rays({k:q for k,q in base.items()if b[k][2]<161},b)[0])
    coverage.fine(optic.rays({k:q for k,q in base.items()if b[k][2]<540 and b[k][5]>465},b)[0])
    sight.near(optic.rays({k:q for k,q in base.items()if b[k][2]<540 and b[k][5]>465},b)[0])
if __name__=='__main__':run(*map(Path,sys.argv[1:4]))
