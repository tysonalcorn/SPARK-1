# SPDX-License-Identifier: MIT
"""Partition only at G46 sector boundary. No OEM rotor construction implied."""
from core import *
def replay():
    v=read_gauge('vehicle')
    old=v.pop('G46_HJ2_90')
    a=old.intersect(cub(-80,80,-325,-299,870,1000)).clean()
    b=old.intersect(cub(-80,80,-299,-210,870,1000)).clean()
    assert len(a.Solids())==len(b.Solids())==1 and a.isValid() and b.isValid()
    assert abs(a.Volume()+b.Volume()-old.Volume())<1e-4
    sub=read_gauge('index_minus_one')
    static={k:s for k,s in v.items() if k not in sub}|{'housing':b}
    results=[];cases=[]
    for n in data('index_scene'):
        angle=float(n['angle'])
        def turn(shape):return shape.rotate((-12.6,0,930),(-12.6,1,930),angle)
        rotor=turn(a)
        screws={k:turn(v[k])for k in sub if k.startswith('G46_output')}
        compare(str(angle)+'-fixed',{'output_face':rotor},static,results)
        compare(str(angle)+'-threads',screws,{'output_face':rotor,'housing':b},results)
        if angle==-1:
            export('index_option',sub|{'output_face':rotor,'housing':b})
            compare('replacement',sub,static,results)
        cases.append(dict(deg=angle,max_mm3=max(r['mm3'] for r in results if r['label'].startswith(str(angle)+'-')),mass_ratio=a.Volume()/old.Volume(),gap_mm=rotor.distance(static['G46_face'])))
    save('partition',cases);save('partition_fit',results)
if __name__=='__main__':replay()
