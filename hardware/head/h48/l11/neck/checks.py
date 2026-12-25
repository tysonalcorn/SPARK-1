"""Independent sensitivity calculations for a bench-held, de-energized surrogate only."""
from pathlib import Path
from itertools import product
from math import pi,sqrt
import csv
D=Path(__file__).resolve().parent
def emit(name,data):
    with (D/(name+'.csv')).open('w',newline='')as f:
        w=csv.DictWriter(f,data[0],lineterminator='\n')
        w.writeheader()
        for row in data:w.writerow({k:round(v,6)if type(v) is float else v for k,v in row.items()})
def read(name):
    with (D/name).open()as f:return list(csv.DictReader(f))
def stack():
    tests=[]
    for screw,L,seat,depth,tip,od,head,hd,shank,load in [
        ('M5',16,6.5,18,1.,10,9.32,2.63,5,478.83),
        ('M8',25,12.7,21,1.5625,0,13.27,8,8,3500)]:
        # Ignore thread credit in Ø12 registration noses, measure depth below the block.
        for dl,du,dt,e in product([-.15,.15],[-.10,.10],[-.20,.20],[0,.20]):
            gross=L+dl-seat-du
            effective=gross-tip-.50
            inset=depth+dt-gross
            head_land=(od-.05-head-.10)/2-e if od else (12.73-9.10)/2-e
            shaft_gap=((5.65 if od else 8.9)-shank)/2-e
            tests.append(dict(screw=screw,L=L+dl,grip=seat+du,depth=depth+dt,offset=e,effective=effective,
                inset=inset,side_margin=head_land,shaft_gap=shaft_gap,
                pilot_gap=round((12.35-12.05)/2-e,4) if screw=="M8" else "n/a",
                force_trial_N=load,shear_MPa=load/(pi*(4.134 if od else 6.647)*effective/2)))
    emit('stack',tests)
    for k in ('M5','M8'):
        print(k,[min(r[a]for r in tests if r['screw']==k) for a in ('effective','inset','side_margin','shaft_gap')])

def motion():
    # Endpoint fixture placement challenges. Angular motion and impact remain unqualified.
    out=[]
    for build,datum,jaw,seat,elastic in [('screen',.08,.05,.05,.10),('fault',.16,.12,.12,.18)]:
        for di,dj,ds,de in product((-datum,datum),(-jaw,jaw),(-seat,seat),(-elastic,elastic)):
            total=di+dj+ds+de
            out.append(dict(band=build,datum=di,edge=dj,seat=ds,elastic=de,
                            axial_gap=.5-total,side_gap=.6-total,rail_gap=1.2-total,
                            tongue_overlap=5.8+total))
    emit('limits',out)
    for k in ['screen','fault']:
        print(k,min(r['axial_gap']for r in out if r['band']==k))
def loads():
    # One edge takes the whole inert module. Static beam, then vertical elastic energy only.
    W=5.9*9.80665
    L=382
    t=12.7
    I=42*t**3/12
    results=[]
    for stiffness in [1.,4.,16.]:
        delta=W*L**3/(48*69000*I*stiffness)
        for fall in [0.,.50,.78,1.2]:
            factor=1 if fall==0 else 1+sqrt(1+2*fall/delta)
            F=W*factor
            # Eccentricity on catch sole. Hypothetical 8 mm compression lever. No friction.
            uplift=F*(1+19/8)
            results.append(dict(stiffness_factor=stiffness,free_mm=fall,weight_N=W,static_mm=delta,
                 peak_N=F,stroke_mm=delta*factor,total_travel_mm=fall+delta*factor,
                 tongue_MPa=6*F*6.4/(22*6.4**2),bed_gross_MPa=F*L*t/(8*I),
                 single_M8_tension_N=uplift,head_land_MPa=uplift/(pi/4*(12.73**2-9.1**2))))
    emit('energy',results)
    print('peak @.78',[(round(r['peak_N'],1),round(r['total_travel_mm'],2))for r in results if r['free_mm']==.78])
    assert sum(float(r['g'])for r in read('../../l10/neck/register.csv'))/1000+5.2+0.04<5.9
    assert max(float(x['pry_challenge_N'])for x in read('../../l10/neck/reactions.csv')if x['layer']=='lower')<478.83

if __name__=='__main__':
    stack()
    motion()
    loads()
