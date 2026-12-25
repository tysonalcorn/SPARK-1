"""SPARK-1 L9 offline design comparisons. No controller or device I/O."""
import argparse
import csv
from itertools import product
from math import exp, sqrt, isclose
from pathlib import Path

D = Path(__file__).resolve().parent
L8 = D.parent.parent / 'l8'
if not __debug__:
    raise RuntimeError('Enable assertions')
args = argparse.ArgumentParser()
args.add_argument('--distribution',type=Path,help='Optional read-only distribution32 result directory')
ee = args.parse_args().distribution

def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))

def table(name,cols,records):
    with (D/(name+'.csv')).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(cols.split()+['release'])
        for row in records:
            assert len(row)==len(cols.split())
            w.writerow([round(v,7) if isinstance(v,float) else v for v in row]+[0])

def draw(v,r,watts):
    i=2*watts/(v+sqrt(v*v-4*r*watts))
    assert isclose((v-i*r)*i,watts)
    return i

prior=read(L8/'interfaces/power.csv')
loads={v['case']:float(v['output_W']) for v in prior}
assert loads==dict(expression=36.3,protected_bounds=49.75,bound_plus10pct=54.725,lost_limits=83.21)
assert len(prior)==64 and sum(float(r['input_A'])>4 for r in prior)==10
for r in prior:
    i=draw(float(r['source_V']),float(r['path_ohm']),loads[r['case']]/float(r['efficiency']))
    assert abs(i-float(r['input_A']))<.000006
aliases={'expression':'expression','bounded':'protected_bounds','plus10':'bound_plus10pct','lost':'lost_limits'}
ee_lo,ee_hi=3.330445,3.964558
main_lo=10.192229
if ee:
    guards={r['channel']:r for r in read(ee/'guards.csv')}
    assert [float(guards['ring'][k]) for k in ('earliest_A','latest_A')]==[ee_lo,ee_hi]
    assert float(guards['main']['earliest_A'])==main_lo
    source=read(ee/'head.csv')
    assert len(source)==80
    for t in source:
        p=loads[aliases[t['case']]]
        i=draw(float(t['E_V']),float(t['ring_ohm']),p/float(t['eta']))
        assert abs(i-float(t['current_A']))<1e-6
    print('External check: 80 head rows and guard thresholds agree')
print('R31 reproduced',*[draw(v,.15,83.21/.85) for v in (18,20)])

monitor=[]
for u,r,g,e,b,sh in product((79.2,80.8),(.999,1.001),(.995,1.005),
                             (-.00025,.00025),(-.0045,.0045),(.98,1.02)):
    a=((u*1e-6*13700*r+b)/(100*g)-e)/(.003*sh)
    monitor.append((u,r,g,e,b,sh,a))
table('monitor','limit_uA Rfactor Gfactor RTI_V comparator_V shunt_factor trip_A',monitor)
threshold=[m[-1] for m in monitor]
print('INA monitor threshold',min(threshold),max(threshold))
# Windows to qualify, no component guarantees at these settings.
imin,imax=3.60*.90,3.60*1.10
pmin,pmax=79*.90,79*1.10
heads=[]
for (name,p),v,r,eta,n in product(loads.items(),(18,20,23,24,29.4),(.05,.15),(.85,.90),(0,1,2)):
    # 0 = unprotected, 1 = surviving channel, 2 = proposed pair
    total=r+n*(.053+.00306+.010)
    i=draw(v,total,p/eta)
    t=v-total*i
    h=i*i*.053 if n else 0
    # An upstream limiter sees at most branch input watts.
    # The downstream limiter sees at least converter input watts.
    in_band=i<min(ee_lo,min(threshold),imin) and i*v<pmin
    high=i>max(ee_hi,max(threshold),imax)
    watts=p/eta>pmax
    heads.append((name,v,r,eta,n,i,t,i*v,116-i*v,i*i*r,h,60+31.4*h if n else '',
                  int(i<ee_lo),int(high),int(watts),int(in_band),int(v>=23 and n>0)))
table('limits','case input_V pair_ohm eta stages unrestricted_A delivered_V source_W remainder_of_116_W pair_loss_W FET_each_W die_at_60_C below_EE_earliest above_all_I above_PLIM_high below_all_low above_floor_with_guard',heads)
for name in loads:
    a=[v for v in heads if v[0]==name and v[-1] and v[4]==2]
    print(name,'A range, W max, remainder min, FET degC max',
          min(t[5] for t in a),max(t[5] for t in a),max(t[7] for t in a),min(t[8] for t in a),max(t[11] for t in a))
    if name=='lost_limits':
        assert all(t[-3] for t in a)
        assert any(t[-5] for t in a)
    else:
        assert all(t[-2] for t in a)
partial=[]
for name,watts in [('bounded',49.75),('iris_only',49.75+5*(2.072-.65)),
                   ('halo_only',49.75+5*(1.44-.45)),('pitch_only',49.75+12*(2.70-1.50)),
                   ('gaze_only',49.75+5*(1.40-.80)),('mast_only',49.75+5*(2.-1.20)),
                   ('all_lost',83.21)]:
    for v,eta in product((23,29.4),(.85,.90)):
        i=draw(v,.28212,watts/eta)
        partial.append((name,v,eta,watts,i,i*v,int(i<imin and i*v<pmin),int(watts/eta>pmax)))
table('partial','lost input_V eta output_W unrestricted_A source_W hidden_under_both above_PLIM_high',partial)

sources=[(29.4,.085),(25.6,.125),(25.6,.205),(25.2,.205),(24,.125),(24,.205),(22.4,.205)]
survey=[]
ub=23.37
base=ub*draw(ub,.1,85)
for (e,r),eta,(name,p) in product(sources,(.84,.88,.89),loads.items()):
    v=e
    for _ in range(40):
        i=draw(v,.28212,p/.85)
        pack=draw(e,r,46+v*i+base/eta)
        v=e-r*pack
    assert abs(pack*v-46-base/eta-i*v)<1e-5
    survey.append((name,e,r,eta,v,pack,i,46+v*i,main_lo-pack,
                   int(v>=23 and pack<=10 and 46+v*i<=116),int(pack>main_lo)))
table('survey','case E_V common_ohm traction_eta raw_V pack_A unrestricted_head_A upper_W main_early_margin_A within_static_budget main_may_open',survey)
for name in loads:
    sub=[s for s in survey if s[0]==name]
    print(name,'static envelope',sum(s[-2] for s in sub),'of',len(sub),'possible main trip',sum(s[-1] for s in sub))
# R-L challenge from comparator overdrive, omitting eFuse internal limiting.
# Closed-form I^2 t from pre-fault current to the hypothetical switch opening.
from math import log
surge=[]
for v,r,l_uH,delay in product((23,29.4),(.10,.28212),(1,10,50,150,500),(1,3,8,30)):
    L=l_uH*1e-6
    tau=L/r
    end=v/r
    pre=3.0
    detect=max(threshold)+.001/(.003*.98)
    def crossing(i):
        return tau*log((end-pre)/(end-i))
    dt=crossing(detect)+delay*1e-6
    peak=end-(end-pre)*exp(-dt/tau)
    energy=dt*end**2-2*end*(end-pre)*tau*(1-exp(-dt/tau))+(end-pre)**2*tau*(1-exp(-2*dt/tau))/2
    assert pre**2*dt<=energy<=peak**2*dt
    surge.append((v,r,l_uH,delay,detect,1e6*crossing(5),dt*1e6,peak,energy*1000,500*L*peak**2,int(peak>5)))
table('surge','branch_V R_ohm L_uH delay_after_overdrive_us detect_A crosses5_us opens_us peak_A mA2s stored_mJ above5',surge)
print('3 us above 5 A',sum(r[-1] for r in surge if r[3]==3),'of 20')
print('29.4V .28212 ohm 10uH 3us',[r for r in surge if r[:4]==(29.4,.28212,10,3)])
# Static series path logic. A disabled section is an open circuit.
rows=[]
for parked,req,trip,fault in product((0,1),(0,1),('clear','current','watts','stale'),('none','A_high','B_high','A_dark','B_dark','both_high')):
    def enabled(k):
        if fault in (k+'_high','both_high'):
            return True
        return bool(req and not parked and trip=='clear' and fault!=k+'_dark')
    a,b=enabled('A'),enabled('B')
    loop=int(a and b and not parked)
    rows.append((parked,req,trip,fault,int(a),int(b),loop))
    assert not parked or not loop
    if trip!='clear' and fault!='both_high':
        assert not loop
table('series','bridge_missing request detected fault A B powered_loop',rows)

# Anchors are catalog test points, not production settings. Local clamp thermal
# and deglitch screen before relay or aggregate trip. Include failure witnesses.
local=[]
for child,trip_v,trip_lo,trip_hi,run,req,load in [
        ('iris',5,.475,.565,.4,.65,2.072),
        ('halo',5,.475,.565,.25,.45,1.44),
        ('pitch',12,1.17,1.43,.90,1.50,2.70)]:
    for delay_ms in ([3,7.5,11] if child!='pitch' else [129,162,202]):
        local.append((child,trip_v,trip_lo,trip_hi,run,req,load,delay_ms,
                      trip_v*trip_hi*delay_ms/1000,int(trip_lo>run),int(trip_hi<=req),int(trip_hi<load)))
table('branch','child V low_A high_A expression_A target_upper_A failed_A delay_ms ideal_short_J above_run respects_upper below_failed',local)

members={r['id']:r for r in read(L8/'native/members.csv')}
assert len(members)==801
for k,bb in [('J2_EM022_body',[-11,-11,888,11,11,928]),('J2_EM022_rotor',[-3.9,-3.9,928,3.9,3.9,937])]:
    assert list(map(float,members[k]['bounds_mm'].split()))==bb
assert abs(2450-169-sum(float(t['gram']) for t in members.values() if t['frame']=='P')-18.341)<.001
if ee:
    pack=next(r for r in read(ee/'cassette.csv') if r['id']=='maximum_pack')
    b=list(map(float,pack['bounds_mm'].split()))
    assert all(abs(b[j+3]-b[j]-d)<.0001 for j,d in enumerate((236.22,73.66,154.94)))
    obs={r['case']:r for r in read(ee/'access.csv')}
    for k,v in [('service_closed',1),('service_opened',0),('pack_lift',3),('nominal_sweep',0)]:
        assert int(obs[k]['positive_material_pairs'])==v
    assert float(obs['nominal_sweep']['capped_gap_mm'])==1
    print('External check: dimensional and access witnesses agree')
