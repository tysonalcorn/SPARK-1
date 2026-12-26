"""Final-order challenge. Separate plate, shoe and upright swept boxes avoid treating voids as metal."""
from core import *
from collections import Counter
cache=Path(sys.argv[1])
p=readin(D/'parts.csv',D/'Fixture39.zip')
rows=read(D/'parts.csv')
g={i['id']:i['group']for i in rows}
raw=choose(cache,lambda k,b:b[0]<=70 and b[2]<570 and b[5]>390 and b[4]>-148 and b[1]<148)
ref={k:v for k,v in raw.items() if not k.startswith(('F38_','C38_','D38_','J11_SL_panel','J11_SR_panel','CR-','CR2','T9_U0_rear_','Aft','LaserR'))}
ref.update({k:v for k,v in p.items() if g[k]=='carrier'})
t=[]
for label,items in [('mock',p),('body',ref)]:
    early={k:v for k,v in items.items()if not k.startswith(('C24','E25_'))and g.get(k) not in ('panel','skin_hardware','controller')}
    seat={k:v for k,v in early.items() if not k.startswith(('F39_column','F39_foot','F39_b_','F39_lugbolt','F39_screw','face_M5','carrier_plate'))}
    for name,part in p.items():
        if g[name]!='carrier' or name in seat or name.startswith(('F39_lugbolt','F39_screw')):continue
        x,y,z,X,Y,Z=bb(part)
        test(t,'seven up '+label,name,box(x-332,y,z+7,X,Y,Z+7),seat)
        test(t,'lower '+label,name,box(x,y,z,X,Y,Z+7),seat)
    for name,part in p.items():
        if name.startswith(('F39_lugbolt','F39_screw')):
            x,y,z,X,Y,Z=bb(part)
            u,v=(x+X)/2,(y+Y)/2
            # Use full head diameter above entry and major diameter through grip.
            m=5 if name.startswith('F39_screw') else 4
            test(t,'feed '+label,name,cyl(u,v,429,465,2*m),{k:w for k,w in early.items()if k!=name})
            test(t,'bore '+label,name,cyl(u,v,z,429,m),{k:w for k,w in early.items()if k!=name})
    test(t,'3 mm rehearsal',label,box(-412,-104,430,8,114,538),early)
    for w in (2,2.5,3):
        test(t,'post-electronics '+label,str(w),box(-412,-101-w,432-w,8,111+w,534+w),{k:v for k,v in items.items() if g.get(k) not in ['panel','skin_hardware','controller']})
    # Height constrained until the gauge reaches two mm short of the plate.
    test(t,'align at X6 '+label,'Z +2 to 0',box(-49,-101,431,6,111,535),early)
    test(t,'seat '+label,'X6 to X8',box(-49,-101,431,8,111,533),early)
# Terminate registration at upper edge of tab. Compute projected axial release room, not thread pullout.
out=[]
for k,v in p.items():
    if not k.startswith('tab_'):continue
    x,y,z=.5*(bb(v)[:3]+bb(v)[3:])
    s=1 if y>0 else -1
    a=rod((x,119*s,z),(0,s,0),4,25)
    post='post'+str(int(x/62))+'_'+str(s)
    for dz in (.20,.30,.35):
        test(t,'post cross-hole '+str(dz),k,a.translate((0,0,dz)),{post:p[post]})
    out.append(dict(id=k,x=x,y=135*s,z=z,stud_enter_mm=9,drill_to_tap_land_mm=4,retraction_mm=4.25,keeper_room_mm=.32,release=0))
save('stations',out)
save('order',t)
print(len(t),Counter(r['stage']for r in t if r['hits']))
# Portable seed. Only geometry required for the isolated stand, not the vehicle.
with zipfile.ZipFile(cache/'source.zip')as old,zipfile.ZipFile(D/'seed.zip','w')as dst:
    for k in old.namelist():
        if (k.startswith(('rib-10_L_','beam-L1_0_','Fit_T8_U1_front_','Fit_IO14_S_skin_','F38_tnut','F38_railbolt','F38_slot','D38_')) or k in ('rib-10','C38_ctrl')or(k.startswith(('T9_U0_','T9_U1_'))and k.endswith(('_M3','_clip')))or(k.startswith('J11_')and k.endswith('_panel'))):
            dst.writestr(zipfile.ZipInfo(k,(2026,1,1,0,0,0)),old.read(k),compress_type=8)
print('seed',len(zipfile.ZipFile(D/'seed.zip').namelist()))
