"""Reconcile alternative identities without applying their mass credits twice."""
import hashlib,csv,sys
from pathlib import Path
o,l=map(Path,sys.argv[1:3])
def rows(d,f):
    with (d/(f+'.csv')).open() as h:return list(csv.DictReader(h))
def keyed(k):
    t=rows(o,k)
    a={r['id']:r for r in t}
    assert len(t)==len(a)
    return a
def check(a,b):assert abs(float(a)-float(b))<1e-7
a=keyed('complete')
owners=keyed('owners')
print(len(owners),'ledger IDs;',sum(q['installed']=='1' for q in a.values()),'M56 installed')
for name in ['S48_housing','S48_output_face','D_isolator','D_roof','shield']:
    assert a[name]['installed']=='1'and owners[name]['credit_M_drive_vault']=='0'
    print(name,owners[name]['historical_only_kg'],a[name]['action'])
credit=[r for r in owners.values()if r['credit_M_drive_vault']=='1']
assert all(a[r['id']]['installed']=='0'for r in credit)
P={r['case']:r for r in rows(o,'planning')}
m=sum(float(r['historical_only_kg'])for r in credit)
check(m,-float(P['M']['conditional_vault_kg']))
print(len(credit),'conditional retirement debits',round(m,6))
# R60 S55 out/swaps.csv also present in native S56 as in/out-swaps.csv
grow=1.0325902759830148
if len(sys.argv)>3:
    raw=Path(sys.argv[3])
    assert hashlib.sha256(raw.read_bytes()).hexdigest()=='8037d78ea772b372434d528b9ec98842ad5f8f0a1b36539d9e2f4086a5d49d97'
    check(grow,sum(float(q['kg'])for q in csv.DictReader(raw.open())))
h=next(r for r in rows(l,'body37')if r['host']=='S54K'and r['pose']=='park_test'and r['wd']=='5')
new=float(h['kg'])+grow+.367
delta=new-float(P['M']['prior_kg'])
print('C37K on S55 carrying 367g kg, delta vs L32',round(new,5),round(delta,5))
for k in ('M','D'):
    used=keyed(k+'_style')
    assert all(name in used for name in ['S48_housing','S48_output_face','D_isolator','D_roof'])
    x=float(P[k]['carry_screen_kg'])+delta
    print(k,len(used),'styles, C37K subtotal kg',round(x,5),'with conditional credits before absent hardware')
    if k=='M':print('if only exchange of assumed drives credited kg, provisional payload headroom',round(x+m,4),round(100-(x+m-28),4))
for k in ('M','D'):
    hits=[r for r in rows(o,'collar')if r['branch']==k]
    print(k,'upper to changed-lower candidates, positive volumes',len(hits),sum(float(q['mm3'])>1e-5 for q in hits))

