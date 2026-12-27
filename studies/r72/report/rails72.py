# SPDX-License-Identifier: MIT
"""Phase integration, separate reserves and crossover. EE72 is a model only."""
from pathlib import Path
import csv,sys
from collections import defaultdict
from math import isclose
folder=Path(sys.argv[1])
def read(name):
    with (folder/(name+'.csv')).open() as f:return list(csv.DictReader(f))
def close(a,b):
    assert isclose(float(a),b,abs_tol=2e-5,rel_tol=1.e-9),(a,b)
profiles=defaultdict(list)
for q in read('duty'):profiles[q['id'],q['route']].append(q)
packs={q['id']:float(q['pack']) for q in read('matrix')}
nom=1355.4-(29.281-26)*39.5
results={}
for row in read('energy'):
    case,run,env=[row[k] for k in ('id','route','env')]
    phases=profiles[case,run]
    t=sum(float(p['s']) for p in phases)/60
    health=.7 if env=='oldCold' else .8
    temp={'mild':.85,'warm':1}.get(env,.65)
    values=[];stop=(t,'end','end')
    for rail in 'DUA':
        budget=.8*health*temp*(.9*packs[case] if rail=='A' else nom)
        close(row[rail+'cap'],budget)
        cum=elapsed=0.
        for phase in phases:
            q=float(phase[rail])/3600
            interval=float(phase['s'])
            if 1.05*cum<=budget<1.05*(cum+q*interval):
                stop=min(stop,((elapsed+(budget/1.05-cum)/q)/60,rail,phase['stage']))
            elapsed+=interval
            cum+=q*interval
        margin=budget-1.05*cum
        close(row[rail+'Wh'],cum);close(row[rail+'net'],margin)
        values.append(margin)
    close(row['first_min'],stop[0])
    assert stop[1:]==(row['rail'],row['stage'])
    assert int(row['pass_energy'])==(min(values)>=0)
    results[case,run,env]=(t,stop[0],*values)
print('Verified',len(results),'energy rows at phase precision. Three rails remain separate.')
for k in ('B44','A24park','T51','G71mass'):
    mild=results[k,'mixed3','mild'];cold=results[k,'mixed3','cold']
    end=results[k,'survey','mild']
    print('%s D/U/A mild margins %.2f, %.2f, %.2f Wh. Cold D %.2f Wh. Mild four-hour D %.2f Wh. Survey reserve %.2f/%.2f min.'%
          (k,*mild[2:],cold[2],results[k,'mixed4','mild'][2],end[1],end[0]))
case=results['A24park','mixed3','mild']
lo=21-case[2]*.89/3.15
hi=21+case[4]*.82/3.15
# Maximize min(D,A) with one transfer. A change of d W adds 3.15d/0.89 D and removes 3.15d/0.82 A.
best=(.89*lo+.82*hi)/1.71
opt=min(case[2]+(best-21)*3.15/.89,case[4]-(best-21)*3.15/.82,case[3])
print('A24 transfer %.3f to %.3f W. Ideal best %.3f W only leaves %.3f Wh on weakest rail.'%(lo,hi,best,opt))
base=profiles['B44','survey']
hours=sum(float(r['s'])for r in base)/3600
diff=[sum(float(r['hostSaved'])*float(r['s'])for r in profiles[m,'survey'])/3600 for m in ('wired','wiredHigh')]
close(diff[0]-diff[1],3*hours)
print('Processing at +2 or +5 W, paired host-only saving %.3f or %.3f Wh. Crossover %.3f W.'%(*diff,2+diff[0]/hours))
print('No banking camera savings on propulsion. No assumption of arrest while isolated.')

