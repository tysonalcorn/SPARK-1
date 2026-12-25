"""Annular support witnesses for the retained six lower M5 tap gauges."""
from rails import *


def check():
    # Use only the original frame post solids. All are unmodified by either delta.
    src=OUT.parents[4]/'cad'
    for name,digest in [('parts.csv','a953e1f41f9327ae8f9dc97c0417ffbbfe2c22795593163bc8547ecd3f5d9a50'),
                        ('assembly.zip','ea5aa8b956abfd7414cc8233b25ba882d7dbc81c5b91636df28d951291dd7ccc')]:
        assert hashlib.sha256((src/name).read_bytes()).hexdigest()==digest
    with zipfile.ZipFile(src/'assembly.zip') as z:
        frame=dict(zip([r['id'] for r in rows(src/'parts.csv')],m.solids(z,'assembly'),strict=True))
    tests=[]
    for s in (-1,1):
        for i,(x,y) in enumerate([(62,125),(62-10*s,-125),(62+10*s,-125)]):
            label=f'U24_neck{s}_M5x16_{i}'
            post='C30_post_'+('L' if y>0 else 'R')+('1' if s>0 else '0')
            expected=np.array([x*s-4.6,y-4.6,855.5,x*s+4.6,y+4.6,874.25])
            assert np.max(abs(bb(frame[label])-expected))<.001
            shell=frame[post].intersect(box(x*s-7,x*s+7,y-7,y+7,847,865))
            # Exclude contact surfaces by 0.01 mm. A full annulus here cannot qualify a thread.
            for od in (6,7,8,9,10):
                annulus=cz(od/2,855.51,864.99,x*s,y).cut(cz(2.51,855,866,x*s,y))
                missing=annulus.cut(shell).Volume()
                tests.append(dict(part=label,post=post,OD_mm=od,absent_mm3=round(missing,5),
                                  coverage=round(1-missing/annulus.Volume(),6)))
            witness=cz(2.4,846.75,855.4,x*s,y)
            assert access.common(witness,shell)<1e-6
            assert access.common(witness,frame[post])>3
    emit(OUT/'roots.csv',tests)
    print('Min annular fraction by diameter',[(d,min(r['coverage'] for r in tests if r['OD_mm']==d)) for d in (6,7,8,9,10)])

if __name__=='__main__':
    check()
