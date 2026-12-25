"""Bridge early S36 power basis to EE36 reference. Leave the reviewed original sheets intact."""
from pathlib import Path
from math import sqrt
import csv
D=Path(__file__).resolve().parent/'results'
def read(name):
    with (D/(name+'.csv')).open()as f:return list(csv.DictReader(f))
r=read('mission')
with (D/'dispatch.csv').open('w')as out:
    w=csv.writer(out,lineterminator='\n')
    w.writerow('profile delayed minutes raw_Wh delta_service_W updated_Wh EE36_equivalent_Wh protected_Wh remaining_Wh continuous_extra_W release'.split())
    for p in read('energy'):
        high=p['profile']=='high duty'
        extra=(132.722353-132.058824 if high else 71.131765-70.647059)/.9
        both=ee=0.
        for a in r:
            if (a['profile'],a['delayed'])!=(p['profile'],p['delayed']):continue
            demand=float(a['regulated_W'])+(extra if a['load']in ('roll','turn','lip','arm','wait','camera')else 0.)
            def at(P):return float(a['seconds'])*42*2*P/(42+sqrt(42**2-4*.35*P))/3600
            both+=at(demand)
            ee+=at((417.020022 if high else 306.634093) if a['load']=='lip'else demand)
        w.writerow([p['profile'],p['delayed'],p['min'],p['Wh'],round(extra,6),round(both,5),round(ee,5),288,round(1152-both,5),round((1152-both)*60/float(p['min']),4),0])
