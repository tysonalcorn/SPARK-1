# SPDX-License-Identifier: MIT
"""Independent-friendly regression audit, no power or device interfaces."""
from core import *
import numpy as np
def review():
    qa=[]
    def test(label,result):
        print(label,result,flush=True); assert result,label
        qa.append(dict(check=label,result='reproduced'))
    for k,n in [('gear',68),('panel',28),('service',28),('conversion',44),('side_pack',36),('tray_pair',17),('holder_pair',20)]:
        d=read_gauge(k)
        test(k+' BREP',len(d)==(n or len(data(k))) and all(b.isValid()for b in d.values()))
        solid=cq.importers.importStep(str(out/(k+'.step'))).val()
        test(k+' STEP',len(solid.Solids())==len(d)and all(t.isValid() for t in solid.Solids())and abs(sum(t.Volume() for t in solid.Solids())-sum(b.Volume()for b in d.values()))<1)
    def hits(k,tag):return sum(int(r['hit'])for r in data(k)if r['label']==tag)
    for k,tag,n in [('internal','internal',0),('internal','installed tools',2),('synchronized','shoulder',0),
            ('synchronized','wheel',0),('synchronized','draw',2),('synchronized','tool',18),
            ('synchronized','service eyes',0),('rack_fit','seated',0),('rack_fit','late drivers',16),
            ('rack_fit','bench drivers',0),('rack_fit','lateral draw fixture',0),('guard_check','installed',0),
            ('guard_check','restrained',0),('fit90','revised',0),('fit90','case',0),('fit90','retainer',0),('fit90','output',0)]:
        test(k+' '+tag,hits(k,tag)==n)
    test('guard perturbation',len(data('sweep'))==96 and sum(int(q['n'])for q in data('sweep'))==2)
    test('retained contacts',len(data('loss'))==6480 and len(data('azimuth'))==320)
    test('gear matrix',len(data('tie'))==160 and min(float(r['M6_88'])for r in data('tie'))<0)
    test('arm speed',len(data('matrix'))==126 and any(float(r['at_fast']or 1)<0 for r in data('matrix')))
    test('paired current',len(data('split_energy'))==552)
    test('registered negative results',len(data('sill'))==240 and any(float(t['gap'])<0 for t in data('sill')))
    test('final rotor',abs(next(float(r['kg'])for r in data('alloc')if r['scope']=='L24 final rotor')-.00368526)<1e-7)
    test('head sectors',len(data('panel'))==28)
    test('base and shoulder alternative',len(data('option'))==2039 and len(data('parked'))==2034)
    test('reference bodies',len(data('vehicle'))==2010 and len(data('zone'))==1992)
    test('membership',len(set(r['id']for r in data('option')))==2039)
    test('released nothing',all(r['release']=='0' for f in out.glob('*.csv')for r in data(f.stem)))
    test('exterior input',sha256((home/'input'/'S46-full.zip').read_bytes()).hexdigest()=='70772036e3aba338971540f8f2e038910d70fc0bcb636e705dd1d5c0b4af9fc8')
    test('reimport',len(read_gauge('option'))==2039)
    save('qa',qa)
if __name__=='__main__':review()
