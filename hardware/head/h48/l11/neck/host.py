"""Empty host corridors and strip deflection. No host hardware credited."""
from fixture import *
def check():
    with zipfile.ZipFile(D/'fixture.zip')as z:
        f=dict(zip(z.read('parts.txt').decode().splitlines(),solids(z,'parts'),strict=True))
    parts=bench()|f
    b={k:bb(q)for k,q in parts.items()}
    records=[]
    def test(tag,q,omit=()):
        a=bb(q)
        c=[k for k,t in b.items()if k not in omit and min(np.minimum(a[3:],t[3:])-np.maximum(a[:3],t[:3]))>=-.001]
        hits=[k for k in c if common(q,parts[k])>1e-5]
        records.append(dict(test=tag,neighbors=len(c),hits='|'.join(hits)))
        if hits:print(tag,hits)
    for s in (-1,1):
        for j,x in [('P',58),('C',107)]:
            for t in (-1,1):
                k=f'{j}_{s}_{t}'
                test('clearance_'+k,cz(5,755,830,s*x,t*191))
                test('underside_'+k,cz(11,700,807.28,s*x,t*191))
                # A captive tool may actually be limited by the not-yet-modeled receiver.
        moving=[k for k in f if '_C_' in k]
        for lo,hi,left,y,Y in [(799,820,86,-210,210),(820,867,87.6,-181,181)]:
            test(f'strip_{s}_{lo}',m.xyz(box(left,325,y,Y,lo,hi),s,1),moving)
    emit(D/'host.csv',records)
    assert all(not r['hits'] for r in records)
    for typ,width in [('P',52),('C',42)]:
        mass=sum(float(r['model_g'])for r in rows(D/'register.csv')if r['system']==typ and r['batch']!='M5')/2000
        sag=mass*9.80665*382**3/(48*69000*(width*12.7**3/12))
        print(typ,'static strip own mass comparison',round(mass,5),round(sag,5))
if __name__=='__main__':check()
