"""Staged path summary, lead feed, guard load, print and interface readbacks."""
from neck import *
import ast
from collections import Counter
def tab(s):return list(csv.DictReader(open(s+'.csv')))
M=tab('mass');S={r['id']:r['scope']for r in M};U={r['id']:r['group']for r in tab('L21-mass')}
active={r['id']for r in M if r['scope']in ('common','bench')}
bench=sum(float(r['grams'])for r in M if r['id']in active)*.001
total=bench+sum(float(r['grams'])for r in M if r['scope']=='workholding')*.001
print('bench',bench,total)
# Extraction with stowed upper hardware omitted is a distinct upstream sequence.
check=[]
for r in tab('service'):
    filtered=[(k,v)for k,v in ast.literal_eval(r['details'])if U.get(k)!='upper' and k!='crown']
    check.append(dict(assembly=r['assembly'],panel=r['key'],mm=r['travel'],before_crown_hits=len(filtered),before_crown=str(filtered),closed_hits=r['clashes'],release=0))
save('sequence',check)
print('plate hits',Counter((x['assembly'],x['panel'])for x in check if x['before_crown_hits']))
print('drivers',Counter((x['step'],x['tool'])for x in tab('access')if x['order']=='stage' and int(x['hits'])))
print('L fork',[(x['id'],x['tool'])for x in tab('access')if x['order']=='short key'and not int(x['hits'])][:8])
# Bench pull. Horizontal N as prescribed internal sensitivity. Not a rating.
a=[]
for kg in [total,total+.5,total+1]:
 for fx in [0,20,50,100]:
    M0=kg*9.80665*.07071+fx*.3652
    a.append(dict(on_grid_kg=kg,test_N=fx,base_Nm=M0,free_centered_Nm=kg*9.80665*.15,one_edge_bolt_N=M0/.225,release=0))
save('table',a)
print('table',a[2])
# Four bare posts outside load path. Off-axis case is a conservative project screen.
p=[]
for f in [5,20,50,100]:
    m=f*(978.4-908.5)
    hi=m/15+f/2
    p.append(dict(lip_N=f,station_moment_Nmm=m,peak_bolt_tension_N=hi,
       post_nominal_bending_MPa=f*(978.4-877.7)*32/(math.pi*12.7**3),
       M4_tensile_MPa=hi/8.78,seat_nominal_MPa=hi/(math.pi*(3.55**2-2.4**2)),
       slip_moment_at_one_loss_Nmm=m,release=0))
save('guard-load',p)
# Driver access and fastener depth stack. Thread form, fit, coatings and procurement remain open.
e=[]
for L,seat1,pitch,diameter,depth,count,socket in [(14,seat-math.hypot(76,111)-6,.7,4,12,8,'3 AF'),(20,877.7-870.5,.8,5,16.3,4,'4 AF')]:
    g=L-seat1
    e.append(dict(d=diameter,L=L,grip=seat1,station_count=count,AF=socket,nominal_entry=g,full_min=g-.5-.4-2*pitch,full_turns_min=(g-.5-.4-2*pitch)/pitch,root_clearance_min=depth-g-.5-.4,release=0))
save('fasteners',e)
print('thread',e)
# Check rotation of the asymmetric T plate, feed through the narrowest port and aft mouth, no real connector chosen.
B=unpack('bench');R=read('rear')
Q={k:v for k,v in B.items() if k in ['T_cap','T_plate']or k.startswith(('spacer_','J23_','upper_M4_','stay_M5_','foot_M4_','bench_M6','grid'))}
b=[]
for tag in ['feed before saddle','feed through crown','seal installed']:
 for t in [0,1,1.4,1.6,2,3,4]:
    if tag=='feed before saddle':probe=box(-254,-39,-9.5,9.5,874.5+t,892.5+t);pool=Q
    else:
        probe=box(-9.5+t,9.5+t,-9,9,866,991)
        pool=Q|{k:q for k,q in B.items()if k=='crown'or(tag=='seal installed'and k.startswith('split'))}
    hits=[]
    for k,q in pool.items():
        if overlap(bb(probe),bb(q)):
            v=vol(probe.intersect(q))
            if v>1e-4:hits.append((k,round(v,3)))
    b.append(dict(name=tag,shift_mm=t,count=len(hits),details=str(hits),release=0))
save('rear-feed',b)
print('lead',[i['shift_mm']for i in b if not i['count']])
# STEP volume readback of the assembly kit and lead gauges. Names from order file.
a=[]
for stem in ['kit','rear','rejected-100']:
 for (k,v),s in zip(read(stem).items(),cq.importers.importStep(stem+'.step').val().Solids(),strict=True):
    a.append(dict(stem=stem,key=k,v=vol(v),difference=vol(s)-vol(v),valid=int(s.isValid()),release=0))
save('step',a)
print('STEP',len(a),max(abs(x['difference'])for x in a),sum(x['valid']for x in a))
q=tab('plates')
print('slices',sum(float(x['total_g'])for x in q),sum(int(x['seconds']) for x in q),sum(float(x['support_xy_g'])for x in q))
t=tab('interface45/centroids')
W=sum(float(x['signed_g'])for x in t)
Z=sum(float(x['signed_g'])*float(x['z'])for x in t)/W
y=[]
for x in tab('S44-transfer'):
 if float(x['brake']):continue
 w=float(x['kg']);dg=w+W/1e3
 y.append(dict(pack=x['pack'],pose=x['pose'],allowance=x['band'],fairing_delta_g=W,kg=dg,z=(w*float(x['z'])+W*Z/1e3)/dg,release=0))
save('S45-weight',y)
print('S45',W,Z)
