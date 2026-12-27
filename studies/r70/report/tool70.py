# SPDX-License-Identifier: MIT
"""S65 lateral loading and swap arithmetic. Diagnostic study only."""
from pathlib import Path
import csv,sys,math
def read(n):return list(csv.DictReader((Path(sys.argv[1])/(n+'.csv')).open()))
def eq(x,y):assert abs(x-float(y))<.000001,(x,y)
parts=read('parts')
jobs=read('increment')
for kind in ('lever','bar'):
    r,=[r for r in read('summary') if r['scope']==kind]
    sub=[p for p in parts if p['variant']==kind]
    assert len(sub)==int(r['part_count'])
    m=sum(float(p['planned_kg'])for p in sub)
    eq(m,r['offboard_kg'])
    eq(m-.13952255,r['net_kg'])
    eq(float(r['subtotal_kg'])+.13952255,r['no_mass_credit_kg'])
    kept=[j for j in jobs if j['scope'] in ['COMMON',kind.upper(),'GATE']]
    for tier,alias in [('low','low'),('high','high')]:
        paid=sum(float(i[tier+'_USD']) for i in kept if i[tier+'_USD']!='TBD')
        eq(paid,r['incremental_'+alias+'_USD'])
    print(kind,len(sub),'gross %.6f net %.6f kg'% (m,m-.13952255),'partial USD',r['incremental_low_USD'],r['incremental_high_USD'],'unpriced or excluded',sum(i['low_USD']=='TBD'for i in kept))
# G44 adverse 80-deg link 2. Symmetric bolt gravity moment cancels in the nominal attitude.
base=[(.06,40,0),(.135,34,0),(.08,184,0)]
base+=[(float(p['planned_kg']),float(p['local_X']),float(p['local_Z']))for p in parts if p['variant']=='lever']
for row in read('wrist'):
    seq=base+([] if int(row['omit_PGE']) else [(.55,93,0)])
    gravity=sum(m*x for m,x,z in seq)*.00980665
    acc=(sum(m*math.hypot(x,z)for m,x,z in seq)+12*.00089467*17.75)*.0003
    eq(gravity,row['gravity_Nm']);eq(acc,row['dynamic_Nm'])
    F=float(row['vertical_N'])
    load=1.5*(gravity+acc+.184*F)
    eq(load,row['sum_Nm'])
    if F==22.2:print('omitted 550 g brake proxy',row['omit_PGE'],'absolute %.3f Nm, limit %.3f N at 5 Nm'%(load,(5/1.5-gravity-acc)/.184))

