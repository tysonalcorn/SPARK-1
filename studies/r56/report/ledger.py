"""Carry reported totals unchanged. Separately identify the support charge boundary."""
from pathlib import Path
import csv,sys
from decimal import Decimal as D
o=Path(sys.argv[3] if len(sys.argv)>3 else '../S51/studies/s51')/'out'
p=Path(sys.argv[2])/'studies/r55/S50/studies/s50/out'
g=Path('../G52/studies/g52/results')
e=Path('../EE53/hardware/electrical/ee53/tables')
def rows(d,n):
 with (d/(n+'.csv')).open()as f:return list(csv.DictReader(f))
def moment(r,m='kg'):return [float(r[m])*float(r[k])for k in 'xyz']
def check(m,v,r,a='kg'):
 assert abs(m-float(r[a]))<1e-6 and max(abs(n-m*t)for n,t in zip(v,map(float,[r[k]for k in 'xyz'])))<.001
B=rows(o,'bridge')
K=rows(o,'lots')
parts={r['id']:float(r['kg'])for r in rows(o,'new')}
n=[r for r in K if r['kg'].replace('.','').isdigit()]
print('lots with direct mass, total entries, catalog references AUD',len(n),len(K),sum(D(r['lot_AUD'])for r in K if r['each_AUD'].replace('.','').isdigit()))
counts=[]
for t in n:
 keys=t['occurrences'].split()
 assert len(keys)==int(t['qty'])
 assert abs(sum(parts[k]for k in keys)-float(t['kg']))<1e-6
 counts+=keys
print('mapped IDs, unique, installed side kg',len(counts),len(set(counts)),round(sum(parts.values()),7))
assert set(parts)==set(counts)and len(counts)==88
a=sum(float(r['kg'])for r in B)
vec=[sum(float(r[k])for r in B)for k in ('dMx','dMy','dMz')]
base={(r['branch'],r['unit'],r['case']):r for r in rows(p,'E52-mass')}
S=rows(o,'mass');L=rows(o,'L30-mass');C=rows(o,'cross53')
for t in S:
 orig=base[t['branch'],t['kg_each'],t['test']]
 check(a+float(orig['kg']),[x+y for x,y in zip(moment(orig),vec)],t)
for t in L:
 u=next(s for s in S if (s['branch'],s['test'],s['kg_each'])==('fixed',t['object'],t['unit']))
 delta=rows(Path('../L30'),'delta30')
 check(float(u['kg'])+sum(float(r['kg']) for r in delta),[x+sum(moment(r)[k] for r in delta) for k,x in enumerate(moment(u))],t,'mechanical')
ref=next(r for r in S if (r['branch'],r['test'],r['kg_each'])==('fixed','park_test','5.0'))
old=next(r for r in rows(g,'weights') if (r['head'],r['kit'],r['electric'],r['unit'],r['case'])==('S50A-fixed','two','52_fixed','5.0','park_test'))
for t in C:
 v=next(r for r in rows(e,'mass')if(r['study'],r['unit'],r['case'])==(t['placement'],t['unit'],t['load']))
 check(float(v['kg'])+float(ref['kg'])-float(old['kg']),[x+y-z for x,y,z in zip(moment(v),moment(ref),moment(old))],t,'pkg')
print('S51, L30, EE53 confirmed masses and first moments',len(S),len(L),len(C))
active=next(x for x in C if(x['placement'],x['unit'],x['load'])==('reference','5.0','park_test'))
w=-sum(float(t['kg']) for t in B if t['scope']=='legacy support charge')
rr=rows(g,'removed_mass')
q=sum(float(t['kg'])for t in rr)
print('retiring supports, S51 prior kg | G52 placed kg | difference',w,q,round(q-w,8))
print('S51 fixed kg, EE53 kg as booked',float(ref['kg']),float(active['pkg']))
print('same IDs instead of inherited charge only, sensitivity',round(float(ref['kg'])-q+w,6),round(float(active['pkg'])-q+w,6))
print('distinct retained old wall excess kg',round(sum(float(t['kg']) for t in B if t['scope']=='uncertain original wall excess retained'),7))
print('matched support contrast kg',round(float(ref['kg'])-float(old['kg'])-q+w,6))
