"""Original EE47 dimensional study. Use the frozen body sidecar. No fabrication."""
from base import *
from itertools import combinations,product
D=scene()
chg=read(I/'retired.csv')
rm={q['cad_id'] for q in chg if q['cad_id'] and q['cad_id']!='K24_SL09_hub'}
assert len(D)==2035 and len(rm)==104 and rm<=D.keys()
d={k:v for k,v in D.items()if k not in rm}
check=[];edits=[];mass=[];dims=[];load=[];door=[];transfer=[];stamp=[];capt=[]
# Same relief in each layout, remove polymer only
for k,v in list(d.items()):
 if not k.startswith(('T8_L1_','T8_L0_')):continue
 for s in (-1,1):
    for x in (-47,47):
        g=box([x-14,min(s*134,s*170),197,x+14,max(s*134,s*170),209.5])
        if near(bb(v),bb(g)):
            w=v.cut(g);dv=v.Volume()-w.Volume()
            if dv>.001:
                assert w.isValid()
                edits.append(dict(id=k,slot_x=x,side=s,removed_mm3=dv,remaining_solids=len(w.Solids())))
                d[k]=v=w
B={k:bb(v)for k,v in d.items()}
def inspect(c,step,n,s,tgt,vols):
 a=bb(s);hits=[]
 for k,v in tgt.items():
    if near(a,vols[k]):
        vol=s.intersect(v).Volume()
        if vol>.0001:hits.append((k,vol))
 check.append(dict(case=c,stage=step,part=n,tested=len(tgt),clashes=len(hits),hit=' '.join(f'{k}@{vol:.4f}'for k,vol in hits)))
for c in 'ABC':
 N={};M={};G={};groups=[];allow=[]
 def add(k,v,kg,g='fixed'):
    assert k not in N and v.isValid() and v.Volume()>0
    N[k]=v;M[k]=kg if isinstance(kg,(int,float))else v.Volume()*{'Al':2.70,'skin':1.27,'steel':7.85}[kg]*1e-6;G[k]=g
    dims.append(dict(case=c,group=g,key=k,aabb=raw(bb(v)),basis='allowance_or_catalog' if type(kg)!=str else kg,kg=M[k]))
 def put(k,t,kg,g='fixed'):add(k,box(t),kg,g)
 for s in (1,-1):
    def bx(a):
        x,y,z,X,Y,Z=a;return [x,min(s*y,s*Y),z,X,max(s*y,s*Y),Z]
    l='D'if s==1 else'U'
    gc=s==1 and c=='B';double=s==1 and c=='C';y=360 if gc else 320
    for x in [-47,47]:
        put(l+'wing'+str(x),bx([x-12,135,198.5,x+12,y+16,208]),'Al')
    for i in range(1+int(double)):
        name=l+str(i);groups.append((name,s))
        def p(a,t,w='Al',g='fixed'):put(name+a,bx(t),w,g)
        z=208+125*i;zt=z+(288 if gc else 92);xmin=-130 if gc else -166;xmax=130 if gc else 134
        h=zt+(71 if gc else 0)
        # Guides and separate captured saddle. Two metal channel crowns restrain upward release.
        p('bed', [xmin-18,170,z,246,y+19,z+3])
        p('tray',[xmin-9,175,z+3,241,y+5,z+6],'Al',name)
        p('pad',[xmin,180,z+6,xmax,y,z+12],.075,name)
        p('pack',[xmin,180,z+12,xmax,y,zt],15.6 if gc else 6,name)
        if gc:p('M8shroud',[xmin,180,zt,xmax,y,h],.18,name)
        else:
            p('SB50',[152,228,z+20,193,312,z+47],.12,name)
            p('XT60',[202,234,z+20,231,312,z+47],.05,name)
            p('tail',[143,179,z+14,232,226,z+87],.12,name)
        for j,x in enumerate((xmin+30,xmax-60)):
            p('crown'+str(j),[x,175,z+7+(h-z),x+30,y+5,h+11],'Al',name)
            for side,a in enumerate([175,y]):
                p('tie'+str(j)+str(side),[x,a,z+6,x+30,a+5,h+7],'Al',name)
            p('top_pad'+str(j),[x,180,h,x+30,y,h+7],.025,name)
        for j,x in enumerate([xmin-9,xmax+3]):
            p('fence'+str(j),[x,180,z+6,x+6,y,z+38],'Al',name)
        # fore and aft retention stops and independent outboard gate blades
        for j,x in enumerate((xmin+5,xmax-28)):
            p('back'+str(j),[x,170,z+3,x+23,175,z+34])
            p('lock'+str(j),[x,y+5,z+3,x+23,y+11,z+34],'steel',name+'gate')
        for j,x in enumerate([xmin-17,244]):
            p('post'+str(j),[x,170,z+3,x+2, y+17,h+17])
        # roof stays above moving group
        p('deck',[xmin-17,170,h+17,246,y+17,h+20])
        if i==0 and double:
            p('spacer',[xmin-15,170,h+20,xmin-10,y+17,333])
            p('spacer2',[237,170,h+20,242,y+17,333])
        for error,roll in product((0,2,4),(0,.35,1)):
            dz=error+math.tan(math.radians(roll))*(y+5-175)
            transfer.append(dict(case=c,group=name,offset=error,roll_deg=roll,roof_mm=6-dz,fore_mm=3-error,aft_mm=6-error,bed_step_unbridged_mm=dz,vertical_lock_engagement_mm=31-dz))
        for left,right in product((0,1),repeat=2):
            capt.append(dict(case=c,group=name,retained_front=left,retained_aft=right,full_span_two_point=int(left*right),twist_and_loss_open=1))
    roof=h+20
    if s==1:
        # Relocate AM + add isolated 24 V drive controls. Shelf posts clear extraction.
        for j,(key,L,W,H,m)in enumerate([('AM',237,100,41,1.45),('DC24',216,96.5,40,1.19)]):
            f=roof+75*j
            for a,x in enumerate((-140,188)):put(key+'leg'+str(a),[x,184,f,x+4,306,f+10],'Al')
            put(key+'plate',[-140,184,f+10,192,306,f+14],'Al')
            put(key,[-120,196,f+14,L-120,196+W,f+14+H],m)
            put(key+'ends',[L-120,196,f+14,185,196+W,f+14+H],.08)
            if j==0:
                for a,x in enumerate((-140,188)):put(key+'risers'+str(a),[x,184,f+14,x+4,306,f+75],'Al')
        roof+=155
    # Local cap and fascia planning skin. End/skirt blends remain open.
    a=box(bx([-194,172,roof+2,252,y+24,roof+4]))
    b=box(bx([-194,y+22,207,252,y+24,roof+2]))
    add(l+'cap',a,'skin',l+'cover');add(l+'face',b,'skin',l+'cover')
 # Existing central maintenance opening. Controller blank plus loom lanes.
 put('service_plinth',[-70,-79,240,263,79,244],'Al','drive')
 for x in (-62,62):
    put('support'+str(x),[x-8,-38,228,x+8,38,240],'Al')
 for j in range(4):
    x=-68+64*j
    put('cold'+str(j),[x,-48,244,x+6,48,376],'Al','drive')
    put('iGVD'+str(j),[x+6,-47.5,260,x+53.1,47.5,364.2],.300,'drive')
    for s in (-1,1):
        put('J'+str(j)+str(s),[x+6,min(s*47.5,s*91),260,x+53.1,max(s*47.5,s*91),364.2],.055,'drive')
 put('protected_volume',[190,-77,244,262,77,382],0,'drive')
 # Electrical completion growth only. No duplicate traction placeholder or additional L24 brake hub.
 allow=[('drive_fuses_STO_dump_precharge',2.1,222,0,321),('drive_looms',1.05,-13,0,180),('wheel_restraints',2,-13,0,115),('hardware',.85,0,0,230)]
 V={k:bb(v)for k,v in N.items()}
 for name,s in groups:
    if name+'SB50'not in N:continue
    fixed={k:v for k,v in N.items()if G[k]!=name[0]+'cover' and k not in [name+'SB50',name+'XT60']}
    z=V[name+'tray'][2]-3
    inspect(c,'unplug',name+'service',box([145,min(280*s,480*s),z+8,237,max(280*s,480*s),z+70]),d|fixed,B|V)
 assert not edits
 for j,(k,v) in enumerate(N.items()):
    inspect(c,'body',k,v,d,B)
    inspect(c,'local',k,v,dict(list(N.items())[:j]),V)
 for g,s in groups+[('drive',0),('Ucover',-1),('Dcover',1)]:
    # Conservative rectangular translational sweep per component.
    fixed={k:v for k,v in N.items()if G[k]!=g and (g in ['drive','Ucover','Dcover'] or G[k] not in [g+'gate',g[0]+'cover'])}
    for k in N:
        if G[k]!=g:continue
        a=V[k].copy()
        if s==0:a[3]+=455
        elif s==1:a[4]+=255
        else:a[1]-=255
        inspect(c,'withdraw',k,box(a),d|fixed,B|V)
 # Correct signed frame and finish rows from systems.
 def row(id,m,x,y,z):mass.append(dict(case=c,key=id,kg=m,x=x,y=y,z=z))
 for f,sign in [('origin',1),('finish',1),('retired',-1)]:
    for r in read(I/(f+'.csv')):
        row(f+'_'+r.get('id','loaded'),sign*float(r['kg']),*map(float,[r[q]for q in 'xyz']))
 for k,v in N.items():row(k,M[k],*v.Center().toTuple())
 for t in allow:row(*t)
 L=[r for r in mass if r['case']==c]
 m=sum(r['kg']for r in L);x,y,z=[sum(r['kg']*r[h]for r in L)/m for h in 'xyz']
 F=(x+202)/378;R=.5-y/472;maxf=min(max(F,1-F),max(R,1-R));w=math.sqrt(2*.0675*.00635-.00635**2)
 for corner,fraction in [('shared',max(F,1-F)*max(R,1-R)),('limiting',maxf)]:
    for drag in [.25,1]:
        tau=1.5*m*9.80665*(w*fraction+.055*.0675*drag)
        load.append(dict(case=c,kg=m,x=x,y=y,z=z,front=F,right=R,case_load=corner,drag=drag,limiting_fraction=fraction,lip_Nm=tau,margin_Nm=23.6-tau,corner_loss_mm=-(abs(x+13)/189+abs(y)/236)/math.hypot(1/189,1/236)))
 for deg in (0,2,-2,5,-5,10,-10):
    t=math.radians(deg);a=[x*math.sin(t)+y*math.cos(t)for v in (B|V).values()for x in v[::3] for y in v[1::3]]
    door.append(dict(case=c,yaw=deg,min_y=min(a),max_y=max(a),centered_side=(812.8-max(a)+min(a))/2,on_axis=406.4-max(map(abs,a))))
 out=P/'cad';out.mkdir(exist_ok=True)
 items=list(N.items())+[(k,d[k])for k in sorted({e['id']for e in edits})]
 solids=[]
 for k,v in items:
    for q in v.Solids():
        stamp.append(dict(case=c,ordinal=len(solids),key=k,mm3=q.Volume()))
        solids.append(q)
 assembly=cq.Compound.makeCompound(solids)
 assembly.exportStep(str(out/(c+'.step')))
 chk=cq.importers.importStep(str(out/(c+'.step'))).val().Solids()
 assert len(chk)==len(solids) and all(q.isValid()and abs(q.Volume()-r.Volume())<.1 for q,r in zip(chk,solids))
 print(c,len(N),m,x,y,z,flush=True)
for k,r in [('checks',check),('mass',mass),('dims',dims),('loads',load),('door',door),('transfer',transfer),('gates',capt),('solids',stamp)]:write(k,r)
for t in check:
 if t['clashes'] and t['case']=='C':print(t)
