from base import *
def tab(k):return read(O/(k+'.csv'))
assert z.testzip()==None
assert len(rows('vehicle'))==2138 and len(rows('stages'))==1246
checks=tab('fit')
assert len(tab('payload'))==33
for q in checks:
 if q['pass_id'].startswith(('small_slot_','roll_','U_access','uncut_skin','unrelieved')):continue
 assert int(q['overlap'])==0,q
assert sum(int(r['overlap'])for r in checks)==len(tab('clash'))
assert sum(q['pass_id'].startswith('out_')for q in checks)==17
assert abs(float(tab('vehicle')[0]['kg'])-107.46716)<1e-4
assert abs(sum(float(q['kg'])for q in tab('payload'))-8.09215325)<1e-5
t=tab('threshold')[:72];errs=[]
for q,a in zip(rows('crawl'),t,strict=True):
 assert abs(float(q['h'])-1000*float(a['H']))<1e-4
 for f,k in [('DC_W','bus_W'),('Nm','T1'),('phase_proxy','peak_proxy_A'),('copper','cu_W')]:
    errs.append(abs(float(q[f])-float(a[k])))
assert max(errs)<1e-4,max(errs)
assert len(tab('mission'))==432
for q in tab('mission'):
 assert int(q['energy_only'])==int(min(float(q['U_margin']),float(q['D_margin']))>=0)
assert all(r['release']=='0'for path in O.glob('*.csv')for r in read(path))
for p in P.glob('*.step'):
 solids=cq.importers.importStep(str(p)).solids().vals()
 assert len(solids)=={'EE48-exit':36,'EE48-transfer':64,'EE48-cassette':33}[p.stem] and all(s.isValid()for s in solids),[p,len(solids)]
print('G47 reproduced',len(errs),'max',max(errs),'rows',sum(len(read(t))for t in O.glob('*.csv')),'tables',len(list(O.glob('*.csv'))))
print('Nominal sampled withdrawals',sum(int(q['pairs'])for q in checks if q['pass_id'].startswith('out_')))
