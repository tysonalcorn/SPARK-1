"""Compare retained root geometry, no assumption that the bench fits an installed body."""
from fixture import *

def sha(file,digest):
    assert hashlib.sha256(file.read_bytes()).hexdigest()==digest

def compare(root):
    src=root/'studies/s33/results'
    sha(src/'Frame.zip','7a97346eeb1e2eb3e9ab9de279bc75ae19d8efa6a1f16b696847984e5729b3d3')
    sha(src/'parts.csv','3c28ba314d1afddc3d2e7e8c4e0564d4002618f3ec522b16bf25b08a4589e7e2')
    sha(src/'exchange.csv','b71a64afbd8d5bf6c9ec5da01381f1497ba583d6649bf663794e448e52bde52a')
    sha(root/'cad/parts.csv','a953e1f41f9327ae8f9dc97c0417ffbbfe2c22795593163bc8547ecd3f5d9a50')
    sha(root/'cad/assembly.zip','ea5aa8b956abfd7414cc8233b25ba882d7dbc81c5b91636df28d951291dd7ccc')
    def get(path,member,table):
        with zipfile.ZipFile(path)as z:
            return dict(zip((r['id']for r in rows(table)),solids(z,member),strict=True))
    old=get(root/'cad/assembly.zip','assembly',root/'cad/parts.csv')
    new=get(src/'Frame.zip','Frame',src/'parts.csv')
    tools=get(D/'fixture.zip','parts',D/'register.csv')
    retired={r['id']for r in rows(src/'exchange.csv')[:117]}
    assert len(retired)==117 and len(new)==79
    assert not any(i.startswith('U24_neck') for i in retired)
    records=[]
    for row in rows(D/'register.csv'):
        if row['batch']!='M5': continue
        id=row['id']
        x,y=(bb(tools[id])[:2]+bb(tools[id])[3:5])/2
        post='C30_post_'+('L'if y>0 else 'R')+('1'if x>0 else '0')
        portal='portal_'+post[-2]
        assert post in retired
        pk='Body_P_'+id.split('_')[2]+'_'+id.split('_')[3]
        for label,k,shape in [('S30',post,old[post]),('S33',portal,new[portal]),('bench',pk,tools[pk])]:
            zone=box(x-7,x+7,y-7,y+7,847,865)
            shell=shape.intersect(zone)
            clash=common(shell,tools[id])
            assert clash<1e-5
            witness=0 if label=='bench' else common(shell,tools[pk])
            assert witness>100 if label!='bench' else witness==0
            for d in (7,8,10,12):
                ann=cz(d/2,855.51,864.99,x,y).cut(cz(2.51,855,866,x,y))
                coverage=1-ann.cut(shell).Volume()/ann.Volume()
                records.append(dict(model=label,part=k,axis=id,diameter=d,fraction=round(coverage,7),
                                    shaft_clash_mm3=round(clash,6),block_in_body_mm3=round(witness,6)))
                if label=='bench': assert abs(coverage-1)<1e-5
    assert len(records)==72
    for r in records:
        if r['model']=='S30':
            b=next(t for t in records if t['model']=='S33' and t['axis']==r['axis'] and t['diameter']==r['diameter'])
            assert abs(r['fraction']-b['fraction'])<1e-5
    emit(D/'roots.csv',records)
    print('root rows',len(records),min(r['fraction']for r in records))

if __name__=='__main__':compare(Path(sys.argv[1]))
