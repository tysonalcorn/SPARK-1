"""Partition all CAD pieces, stock packs and unknowns. A study overlay only. USD snapshot 2026-12-25."""
from core import *
from collections import Counter
from math import pi
rows=read(D/'parts.csv')
q={r['id']:r for r in rows}
bill=[]; mapped=set()
def lot(l,pre,detail,source='',unit=None,buy=None,note=''):
    ids=[n for n in q if (pre(n) if callable(pre) else n.startswith(pre))]
    assert ids and not set(ids)&mapped,(l,ids)
    mapped.update(ids)
    qty=buy or len(ids)
    kg=sum(float(q[n]['solid_g'])for n in ids if q[n]['solid_g']!='unknown')/1000
    bill.append(dict(lot=l,item=detail,installed=len(ids),purchase_qty=qty,usd_ref_each=unit if unit else 'TBD',partial_reference_usd=f'{unit*qty:.2f}' if unit else 'TBD',proxy_kg=round(kg,6) if kg else 'unknown',basis=source,hold=note,ids=' '.join(ids),release=0))
A='https://8020.net/'
P='https://www.pgb-europe.com/en-gb/'
lot('P1','bench_plate','6061 plate 300 x 300 x 12.7','results/parts.csv',note='flatness and capture, through holes and underside spot faces')
lot('P2','floor_M5','M5 x 40 socket reference','results/parts.csv',note='14 gross engagement, 4 mm nominal hole remainder, end tap and ligament open')
lot('R1',lambda k:q[k]['group']=='frame' or k.startswith('skid'),'20-2020 slotted section, stock mm',A+'20-2020.html',.0131,5200,'18 local cuts. Compare profile and fit. Add three cut charges separately.')
lot('R2',lambda k:k.endswith('_gusset'),'14060 corner reference',A+'14060.html',1.31,note='independent dimension and tool confirmation including tabs')
lot('R3',lambda k:q[k]['group']=='bracket' and not k.endswith('_gusset'),'75-3581 M5 with 14122, pair',A+'75-3581.html',.90,56,'112 installed pieces in 56 packs, verify screw, no extra nuts')
lot('S1','tab_','16 repeated aluminum blocks 15.6 x 31.36 x 30','results/stations.csv',note='match drilling jig and clamping seat, treat all as single fabrication lot')
lot('S2','stop_','SHF-M4-25-A2 transverse locating stud comparison','https://accu-components.com/us/torx-head-flat-point-set-grub-screws/658485-SHF-M4-25-A2',note='no shear rating credit, confirm root and projection, seat jam and torque')
lot('S3','spacer_M5','M5 x 30 button fastener','results/parts.csv',note='gauge only, 9.32 x 2.75 head, verify engagement at slot')
lot('S4',('spacer_nut','F39_slot','F39_tnut'),'14122 slot nut reference outside R3',A+'14122.html',.37,note='32 tab plus four carrier, check thickness and pullout')
lot('S5',('J11_','Fit_'),'eight original PETG exterior mesh studies','results/skin.csv',note='same geometry once, weighed yield, supports and slicer open')
lot('S6',lambda k:k.startswith('T9_')and k.endswith('_M3'),'captive M3 special 11 overall, major 3.5','results/parts.csv',note='reduced shank 2, head 6 x 1, no generic matching fastener verified')
lot('S7',lambda k:k.startswith('T9_')and k.endswith('_clip'),'retainer OD 5.6 x 0.45','results/parts.csv',note='mate S6 only after retention and removal tests')
lot('C1','carrier_plate','controller backing 215 x 106 x 6','results/parts.csv',note='machine spot and tap loose, gauge heads before trial')
lot('C2','F39_column','19.05 x 19.05 x 96 upright','results/parts.csv',note='cross-axis blind depth and runout review')
lot('C3','F39_foot','124 x 31.75 x 4 relieved strap','results/parts.csv',note='machine as pair and check head lands')
lot('C4',lambda k:k in ['F39_lug1','F39_lug-1'],'20 x 31.75 x 20 front lug','results/parts.csv',note='two offset through taps per lug, no central vertical tap')
lot('C5',('F39_b_','F39_lugbolt'),'pgb 007991101004000123 M4 x 12 010.9',P+'204575/hex-sock-scr-010-9-iso10642-m4x12-zp',note='HEX2.5 reduced head capacity, dimensions only, purchase qty here is loose demand')
lot('C6','F39_screw','pgb 007991100005000103 M5 x 10 010.9',P+'204157/hex-socket-scr-010-9-ft-iso10642-m5x10',note='HEX3 same restrictions')
lot('C7','face_M5','pgb 007991100005000163 M5 x 16 010.9',P+'204163/innensechsschraube-010-9-vg-d7991-m-5x16',note='HEX3 same restrictions, carton 500 not costed')
lot('C8','F39_railbolt','M5 x 25 socket envelope','results/parts.csv',note='M5 head 8.75 x 5, verify against slot and driver')
lot('C9','D39_','M4 x 8 socket envelope','results/parts.csv',note='5 nominal engagement, 1 bottom margin only')
lot('C10','C39_ctrl','unpowered E-2D-F3 fit dummy only','https://b-drives.com/wp-content/uploads/eWheel_family_2025.pdf#page=12',note='mechanical blank to represent assumed depth, no purchase of controller')
assert set(q)==mapped
save('lots',bill)
cuts=[]
for j,raw,layout in [(1,1800,[657,657,230,230]),(2,1800,[657,657,230,230]),(3,1600,[230,230,220,220]+6*[104])]:
    cuts.append(dict(blank=j,mm=raw,local_cuts=' '.join(str(x)for x in layout),installed_mm=sum(layout),kerf_mm=3*len(layout),remaining_mm=raw-sum(layout)-3*len(layout),cut_fee_usd='3.00',release=0))
save('cuts',cuts)
assert sum(i['installed_mm']for i in cuts)==5072
grams=sum(float(i['solid_g'])for i in rows if i['solid_g']!='unknown')
partial=sum(float(b['partial_reference_usd'])for b in bill if b['partial_reference_usd']!='TBD')+9
assert abs(partial-177.52)<.01
print('lines proxy_g reference',len(bill),grams,partial)
# Force needs, no structural release. 100 N is an imposed challenge, not operator permission.
forces=[]
def need(case,metric,value,unit,assumption):
    forces.append(dict(case=case,metric=metric,value=round(value,5),unit=unit,assumption=assumption,release=0))
F=100
for k,z,span in [('bench',175.3,260),('uprights',208,124)]:
    M=F*(865-z)
    N=M/span
    need(k,'base moment',M/1000,'Nm','100 N across short direction at Z865, no restoring credit')
    need(k,'tension line',N,'N','full spacing and planar action only, not a lost-fastener bound')
    need(k,'single fastener nominal stress if entire line local',N/(14.2 if k=='uprights'else 36.6),'MPa','M5 or M8 effective tensile area, no preload or prying')
    need(k,'one screw shear',100/(14.2 if k=='uprights' else 36.6),'MPa','take full side load, ignore friction')
# One tab challenged by all gravity of the largest plate, its own hardware, and an in-plane registration error.
g=9.80665
m=max(float(i['solid_g'])for i in rows if i['group']=='panel')+sum(float(q[n]['solid_g'])for n in q if 'U0_rear_L_0' in n)
force=3*g*m/1000
need('single tab','tripled weight',force,'N','largest solid panel and one set of tab hardware')
need('single tab','stud thread-root bending',32*force*14/(pi*3**3),'MPa','14 mm offset to one core wall and 3 mm assumed root')
need('single tab','post wall bearing',force/(3*1.57),'MPa','one 1.57 mm root web only, no slot lip credit')
need('single tab','pair opening force',force*32/19,'N','local gravity eccentricity only, panel leverage separate')
need('single panel','unresolved roll',force*170/1000,'Nm','170 mm reach beyond screw line with one panel screw lost, no standby support established')
# Single vertical reaction on one foot and half of plate pins. No drive-unit rating inferred.
for dummy in [.25,1.,2.]:
    mass=dummy+sum(float(i['solid_g'])for i in rows if i['group']=='carrier' or i['id'].startswith('D39_'))/1000
    N=mass*g*3
    need('dummy '+str(dummy),'whole isolated load',N,'N','inert added kg, 3x weight on one strap')
    need('dummy '+str(dummy),'simple strap bend',N*103/4*6/(19.05*4**2),'MPa','103 nominal span, midload, ignores holes and joint bending')
    need('dummy '+str(dummy),'single good M4 direct tension',N/8.78,'MPa','8.78 effective area proxy only, ignores prying')
need('old lug','drill point overrun',1.65/np.tan(np.radians(59))-.20,'mm','118 degree tip, conservative cylindrical shank')
need('new lug','min separation',9-2.8-2,'mm','M4 through tap against transverse bore, 0.2 positioning each leaves 3.8')
need('new column','axis separation to point',446-2.5-442,'mm','M4 bottom drill against M5 major')
need('new column','countersink web',28.4-18.6-8.8,'mm','diameter at strap face, ±0.1 per station gives 0.8')
need('new rear foot','slot reserve',418.90-(415+3.66),'mm','nominal engagement, verify actual pgb, slot and seat')
save('loads',forces)
# Catalog section properties apply to the reference only. No strength credit for modified stock.
extra=[]
for factor in (1,2,4):
    P=100/factor
    for reduction in (1,.75):
        s=P*657*10/(6826*reduction)
        extra.append(dict(loaded_posts=factor,retained_I_fraction=reduction,assumed_side_N=100,each_N=P,stress_MPa=round(s,4),bare_yield_ratio=round(172.37/s,4),ideal_clamp_tip_mm=round(P*657**3/(3*68947.6*6826*reduction),4),release=0))
save('flex',extra)
metal='https://www.onlinemetals.com/en/buy/aluminum/'
sources=[
('P1','24273','0-5-aluminum-plate-6061-t651-domestic',224.30,'12 x 12 x 0.5 in','300 square by 12.7. Edge stock 4.8 total, thickness assumed as delivered.'),
('S1','1174','0-625-x-1-25-aluminum-rectangle-bar-6061-t6511-extruded',29.06,'24 x 1.25 x 0.625 in','16 x 30, 3 kerf each leaves 81.6. Confirm nominal 0.275 and 0.39 total cross trim.'),
('C1 + C3','24271','0-25-aluminum-plate-6061-t651-domestic',112.15,'12 x 12 x 0.25 in','215 x 106 and two 124 x 31.75 rows, machine 6 and 4 thick.'),
('C2','1115','0-75-aluminum-square-bar-6061-t6511-extruded',10.28,'12 x .75 x .75 in','2 x 96. Nominal 19.05 faces without cleanup.'),
('C4','17673','1-x-1-25-alum-rectangle-bar-6061-t6511-extruded',23.02,'12 x 1 x 1.25 in','2 x 20. Trim 25.4 to 20. Check as received width 31.75.')]
save('stock',[dict(lot=l,stock_mpn=p,buy_reference=unit,qty=1,reference_USD=cost,scope=note,url=metal+slug+'/pid/'+p,release=0)for l,p,slug,cost,unit,note in sources])
assert abs(sum(r[3]for r in sources)+partial-576.33)<.01
# Budget scenarios are separate from the vehicle rollup. Use one color for fit testing.
V=sum(float(r['cm3'])for r in rows if r['group']=='panel')+4.992223+9.123223
save('filament',[dict(variant='all panels and both coupons one color',cm3=round(V,3),density_g_cc=1.27,factor=f,spools_kg=int(np.ceil(V*1.27*f/1000)),proxy_USD=round(np.ceil(V*1.27*f/1000)*21.99,2),source='procurement/filament/prices.csv',release=0)for f in (1,1.2,1.65)])
# Relative replacement mass. Geometry volume in mm^3 divided by 1e6 gives kg per g/cc.
ref=read(D/'basis.csv')
old=[r for r in ref if r['id'].startswith(('F38_','D38_'))or r['id']=='C38_plate']
def proxy(r):return 2.7 if r['id'].startswith(('F38_lug-','F38_lug1','C38_plate','F38_foot','F38_column'))else 7.85
prior=sum(float(r['kg_per_density'])*proxy(r)*1000 for r in old)
next_mass=sum(float(r['solid_g'])for r in rows if r['group']in('carrier','controller')and r['id']!='C39_ctrl')
print('carrier prior new change plus guide',prior,next_mass,next_mass-prior,next_mass-prior+52.413)
save('change-mass',[dict(source='S38b hardware and D38 gauges out',grams=round(-prior,4),release=0),dict(source='S39 controller hardware in',grams=round(next_mass,4),release=0),dict(source='G39 revised saddle net per G39 handoff',grams=52.413,release=0)])
# Nominal countersinks challenged with the other EE group envelopes. OD/rim tolerances unverified.
cases=[]
for size,ods in [(4,[7.64,8,8.96]),(5,[9.43,10,11.2])]:
    for od,error in product(ods,[-.1,0,.1]):
        recess=.1+(size*2-od)/2+error
        cases.append(dict(M=size,head_mm=od,axial_error=error,assumed_land=.3,recess_mm=round(recess,4),protrusion=int(recess<-.00001),release=0))
save('seat-sensitivity',cases)
