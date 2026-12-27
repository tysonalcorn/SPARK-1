# SPDX-License-Identifier: MIT
"""Mass and propulsion sensitivities. Preserve all provisional loads."""
import csv,sys
from pathlib import Path
S,G,L=map(Path,sys.argv[1:])
def read(d,n):
    with (d/(n+'.csv')).open() as f:return list(csv.DictReader(f))
def one(a,**kw):
    r,=[r for r in a if all(r[k]==v for k,v in kw.items())]
    return r
def near(x,y):assert abs(x-float(y))<1e-5,(x,y)
p=one(read(S,'Pmass'),pose='park')
d=sum(float(r['kg'])for r in read(S,'Pdelta'))
near(d,p['delta_kg'])
base=one(read(G,'mass'),head='park',case='B',pose='park',case_mass='geometry')
near(float(base['chassis_l42'])+float(base['net_mech']),p['from_kg'])
# Use measured-in-the-model slope of the unchanged drive workload across paired study rows.
a,b=[one(read(S,'branches'),head='L44-high',relay_no_credit='0',logic='24',route='mixed3',growth=n) for n in ('0','7')]
slope=(float(b['drive_Wh'])-float(a['drive_Wh']))/7
a0=one(read(G,'power'),case='B',contact='trial',bus_aux='24',route='mixed3',condition='mild')
near(float(a0['kg'])+d,a['kg'])
near(float(a0['drive_Wh'])+d*slope,a['drive_Wh'])
for h in read(L,'heads45'):
    before=one(read(S,'loaded'),head='L44-'+h['mode'],relay_no_credit='0')
    near(float(h['L42_delta'])-float(h['change']),before['replace_head'])
    m=float(before['planning'])+float(h['change'])
    q=one(read(L,'platform45'),source='S63',mode=h['mode'],pose='park',basis='geometry')
    diff=float(p['kg'])-float(q['ref'])
    actual=float(q['kg'])+diff+float(before['EE67'])+float(before['to_reach_bus'])
    near(actual,m)
    newer=one(read(L,'platform45'),source='S63P',mode=h['mode'],pose='park',basis='geometry')
    near(float(q['kg'])+d,newer['kg'])
    near(float(p['kg']),newer['ref'])
    for cred in ('0','1'):
        r=one(read(L,'combined45'),mode=h['mode'],relay_no_credit=cred)
        near(m+.4*int(cred),r['trial'])
        near(m+.4*int(cred)+7,r['growth'])
    gap=float(a['spare_drive_Wh'])-slope*(m-float(a['kg']))
    print(h['mode'],'S63-P increment vs S63 geometry kg',round(diff,6),'P planning / no relay credit kg',round(m,4),round(m+.4,4),'3h traction margin proxy Wh',round(gap,3))
print('No revised yaw power, drive duty or performance validation. Upper energy cannot offset traction demand automatically.')

# Independent interpolation on aggregates instead of reusing L45 stage logic.
rows=read(L,'route45')
assert len(rows)==24
for r in rows:
    k=dict((a,r[a])for a in ('logic','relay_no_credit','route'))
    a,b=[one(read(S,'branches'),head='L44-high',growth=n,**k) for n in ('0','7')]
    m=float(one(read(L,'combined45'),mode='high',relay_no_credit=r['relay_no_credit'])['trial'])
    near(m,r['kg'])
    ratio=(m-float(a['kg']))/7
    t=float(a['min'])/60
    u=float(a['upper_reference_Wh'])+t*float(r['sensor_W'])
    v=float(a['drive_Wh'])+ratio*(float(b['drive_Wh'])-float(a['drive_Wh']))
    near(u,r['U_Wh']);near(v,r['D_Wh'])
    near(666.835472-u,r['U_margin']);near(666.835472-v,r['D_margin'])
    if k['logic']=='24' and k['relay_no_credit']=='0' and float(r['sensor_W'])>0:
        print(k['route'],'with sensor allowance, upper/drive demand Wh',round(u,3),round(v,3),'equivalent individual dispatches, neglecting overhead',round(u/666.835472,3),round(v/666.835472,3))

