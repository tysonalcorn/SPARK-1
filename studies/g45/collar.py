# SPDX-License-Identifier: MIT
"""Import the differential, not a second S45 upper. Cases retained for independent audit."""
from guard import *
def check():
    z=package('L23')
    rec=read(z.read('integration.csv'));rows=read(z.read('mix45/cases.csv'))
    def match(t):
        return next(r for r in t if all(r[k]==v for k,v in [('pose','park'),('load','task'),('model','FOUR'),('pack','N40'),('level','mid')]))
    before=match(rows);now=match([r for r in rec if r['band']=='schedule'])
    a=next(r for r in data('balance')if float(r['wheel'])==5 and float(r['bay'])==20 and r['pose']=='park')
    m,b,n=float(a['total']),float(before['kg']),float(now['kg'])
    cg={k:(m*float(a[k.upper()])+n*float(now[k])-b*float(before[k]))/(m+n-b)for k in 'xyz'}
    save('collar_ledger',[dict(old=m,ref=b,alternate=n,increase=n-b,total=m+n-b,spare=110-(m+n-b),**cg)])
    # EE46 crossing envelope is separate. Intake with rotational stability and workholding not assumed.
    lo,hi=-102,699
    lower=read_gauge('pod')
    t=cub(lo,hi,-89,89,248,335)
    records=[]
    for k,q in lower.items():
        records.append(dict(id=k,deltaZ=248-dims(q)[5],separation=q.distance(t)))
    assert min(r['deltaZ']for r in records)>=24.9999
    save('upper_slot',records)
    print(cg,m+n-b,min(r['separation']for r in records))
if __name__=='__main__':check()
