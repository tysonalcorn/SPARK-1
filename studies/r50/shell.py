from meshcheck import *

base=model(s/'results/S46-full.zip')
split=model(s/'split/electrical-alternate.zip')
print('Assembly lengths',len(base),len(split))
mesh(s/'print',base);mesh(s/'split',split)
for label,group in [('base',base),('split',split)]:
    bbox={n:bb(a)for n,a in group.items()}
    spans=[(min(b[i]for b in bbox.values()),max(b[i+3]for b in bbox.values())) for i in range(3)]
    print(label,'bounds',[(round(a,4),round(b,4))for a,b in spans])
    print(label,'high bodies',sorted([(round(v[5],4),k) for k,v in bbox.items() if v[5]>1140.0],reverse=True)[:12])
    print(label,'pod crowns',[(k,round(v[5],3)) for k,v in bbox.items()if k.startswith('W9_L')and k.endswith('crown')])
head=[r['cad_id'] for r in rows(s/'ledger/parked.csv')if r['module']=='L24']
assert len(set(head))==678
assert set(head)-set(base)=={'J24_door'+str(i) for i in range(4)}
head=sorted((set(head)&set(base))|{n for n in base if n.startswith(('Q0_','Q1_','Q2_','Q3_'))})
assert len(head)==702
assert all(max(abs(x-y) for x,y in zip(bb(base[k]),bb(split[k])))<1e-5 and abs(base[k].Volume()-split[k].Volume())<.001 for k in head)
print('All 702 adjusted head IDs retained with matching bounds and volumes')
entries=rows(s/'results/exchange.csv')
assert len(entries)==2033 and set(base)-set(q['body']for q in entries)=={'D24_exclusion','S25_dummy'}
for k in sorted({r['module'] for r in entries}):
    ordered=[r['body'] for r in entries if r['module']==k]
    imported=steplist(s/'exchange'/k)
    worst=max(abs(base[j].Volume()-a.Volume())/base[j].Volume() for j,a in zip(ordered,imported,strict=True))
    dim=max(max(abs(x-y) for x,y in zip(bb(base[j]),bb(a))) for j,a in zip(ordered,imported))
    print(k,len(imported),'max relative volume, dimensional difference',format(worst,'.5g'),format(dim,'.5g'))
    assert dim<.01 and worst<.001
