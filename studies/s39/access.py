"""Installation, pull-out, staged driver gauges. Every row is virtual and unreleased."""
from core import *
cache=Path(sys.argv[1])
p=readin(D/'parts.csv',D/'Fixture39.zip')
g={r['id']:r['group']for r in read(D/'parts.csv')}
def pick(*groups):return {k:v for k,v in p.items() if g[k]in groups}
frame=pick('base','frame','bracket')
bare={k:v for k,v in p.items() if g[k]not in ['skin_hardware','panel']}
tests=[]; contact=[]
def row(phase,k,probe,group):
    test(tests,phase,k,probe,group)
def dist(s,t):
    a=p[s];b=p[t]
    contact.append(dict(part=s,mate=t,seat_gap_mm=round(a.distance(b),6),release=0))
for k,v in p.items():
    if g[k]=='bracket' and k.endswith('M5'):
        path,z,i,j,axis,_=k.split('_')
        i,j,z=int(i),int(j),int(z)
        if axis=='rail':direct=(0,0,1 if z in (198,218)or(z==415 and path=='beam')else -1)
        elif path=='rib':direct=(0,-j,0)
        else:direct=(i if path=='heel'else -i,0,0)
        c=.5*(bb(v)[:3]+bb(v)[3:])
        a=np.array(direct);tip=c+a*(np.abs(a)@(bb(v)[3:]-c)+.01)
        row('open cage short bit',k,rod(tuple(tip),direct,4.8,33),frame)
        row('open cage straight bit',k,rod(tuple(tip),direct,4.8,95),frame)
    if k.startswith('floor_M5'):
        x,y=bb(v)[:2]+4.25
        row('underside bench clear',k,cyl(x,y,85,177,7),frame)
        dist(k,'bench_plate')
    if k.startswith('tab_'):
        tag=k[4:];s='T9_'+tag+'_M3'
        x,y,z=(bb(v)[:3]+bb(v)[3:])/2
        def side(a):return a if y>0 else a.mirror('XZ')
        # Thread major OD stays within full drill model until the clip approaches.
        a=rod((x,157.94,z),(0,1,0),3,161.44+4.25-157.94)
        row('M3 disengage 4.25',s,side(a),{k:v})
        dist(k,s)
        dist(k,'stop_'+tag)
        # Pilot enters before the bolt pair, outside other mounted panels.
        others={i:w for i,w in bare.items() if tag not in i or i.startswith('spacer_nut')}
        row('stud approach',tag,side(rod((x,119,z),(0,1,0),4,70)),others)
        row('tab approach',tag,side(box(x-7.8,135,z-15,x+7.8,220,z+15)),others)
    if k.startswith('F39_lugbolt')or k.startswith('F39_screw'):
        x,y,z=(bb(v)[:3]+bb(v)[3:])/2
        row('foot to rail before controller',k,cyl(x,y,bb(v)[5]+.01,560,6),{n:w for n,w in bare.items() if g[n]!='controller'})
        dist(k,'F39_foot'+str(int(np.sign(y))))
    if k.startswith('F39_b_'):
        x,y,z=(bb(v)[:3]+bb(v)[3:])/2
        row('wrong foot after lug',k,cyl(x,y,335,bb(v)[2]-.01,6),pick('carrier'))
        row('detached foot first',k,cyl(x,y,335,bb(v)[2]-.01,6),{i:w for i,w in pick('carrier').items()if not i.startswith(('F39_lug','F39_railbolt','F39_slot','F39_screw','F39_tnut'))})
        dist(k,'F39_foot'+k.split('_')[2])
    if k.startswith('face_M5'):
        x,y,z=(bb(v)[:3]+bb(v)[3:])/2
        row('detached plate mount',k,rod((-110,y,z),(1,0,0),7,118.05),pick('carrier'))
        dist(k,'carrier_plate')
    if k.startswith('F39_railbolt'):
        x,y,z=(bb(v)[:3]+bb(v)[3:])/2
        a=rod((-154,y,z),(1,0,0),10,181)
        row('late lug',k,a,frame)
        row('early lug',k,a,{n:w for n,w in frame.items() if not n.startswith(('rib_-1_415','rib_415_-1_'))})
    if g[k]=='panel':
        x,y,z=(bb(v)[:3]+bb(v)[3:])/2
        front='front'if x>0 else 'rear'
        weight='L'if y>0 else 'R'
        stem='T9_'+('U0'if z<614 else 'U1')+'_'+front+'_'+weight+'_'
        moving={n:(a.translate((0,np.sign(y)*4.25,0)) if n.endswith('M3')else a)for n,a in p.items()if n.startswith(stem)}
        body={n:a for n,a in p.items()if n not in moving and n!=k}
        for n in list(moving):
            if n.endswith('M3'):dist(n,k)
        moving[k]=v
        dist('tab_'+stem[3:]+'0',k)
        dist('tab_'+stem[3:]+'1',k)
        # Open radially before continuing straight to front or back, with neighbor panels present.
        for dy,dx in [(q,0)for q in (1,2,5,8)]+[(8,q) for q in (2,7,30,70,120,165,200)]:
            moved=cq.Compound.makeCompound([q.translate((np.sign(x)*dx,np.sign(y)*dy,0))for q in moving.values()])
            row('panel release',k+' '+str((dy,dx)),moved,body)
save('contact',contact)
save('access',tests)
print('access',len(tests),flush=True)
full=choose(cache,lambda k,b:b[0]<=65 and b[2]<566 and b[5]>389 and b[1]<153 and b[4]>-153 and not k.startswith(('F38_','C38_plate','D38_','C38_ctrl')))
for k,v in pick('controller','carrier').items():row('S38 backfit',k,v,full)
keep=lambda d:{k:v for k,v in d.items()if k not in ['Aft','LaserR','J11_SL_panel','J11_SR_panel','C38_plugs']and not k.startswith(('CR-','CR2','T9_U0_rear_'))and g.get(k)!='controller'}
for label,objects in [('mock',p),('full',dict(full,**pick('carrier')))]:
    obs=keep(objects)
    for y,z in product([-76,86],[436,528]):
        for d in [8,9.5,10.5]:
            row('M4 tool '+label,str((y,z,d)),rod((-350,y,z),(1,0,0),d,351),dict(obs,**pick('controller')))
    for m in [0,1,2,2.5,3,3.1]:
        row('straight '+label,str(m),box(-412,-101-m,431-m,8,111+m,533+m),obs)
        row('elevated '+label,str(m),box(-412,-101-m,432-m,8,111+m,534+m),obs)
    early={k:w for k,w in obs.items() if not k.startswith(('C24','E25_'))}
    row('complete holder rear sweep',label,box(-412,-103,432,50,112,542),{n:w for n,w in early.items() if not n.startswith(('F39_column','F39_foot','F39_b_','F39_lugbolt','F39_screw','face_M5','carrier_plate'))})
    row('complete holder drop',label,box(-74,-103,425,50,112,542),{n:w for n,w in early.items() if not n.startswith(('F39_column','F39_foot','F39_b_','F39_lugbolt','F39_screw','face_M5','carrier_plate'))})
    row('tether gauge only',label,box(-412,-87,438,-47,92,526),obs)
    row('staged +3 backlash',label,box(-412,-104,430,8,114,538),early)
    row('late +3 raised 2',label,box(-412,-104,430,8,114,538),obs)
    row('end stage stroke',label,box(-49,-101,431,8,111,535),obs)
    # Rigid unplugged unit. Y,Z ±2 until staged at the plate. Outer edge no farther forward than X=8.
    for z in [.5,1,1.5]:
        row('last seating '+label,str(z),p['C39_ctrl'].translate((-2,0,z)),obs)
    for k,v in pick('controller').items():
        if k.startswith('D39_'):row('seated M4 '+label,k,v,obs)
    for k,v in pick('carrier').items():
        if k.startswith(('F39_lugbolt','F39_screw')):
            x,y,z=.5*(bb(v)[:3]+bb(v)[3:])
            row('early vertical bit '+label,k,cyl(x,y,bb(v)[5]+.005,558,6),early)
            row('vertical holder bit '+label,k,cyl(x,y,bb(v)[5]+.005,558,6),obs)
save('access',tests)
print(len(tests),sum(r['hits'] for r in tests))
