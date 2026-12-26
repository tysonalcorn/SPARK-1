from capture import *
V=unpack('reference')
N=unpack('capture')
S={k:q for k,q in V.items() if not retire(k)}|N
assert len(S)==2024 and 'post1' in S and 'post_h1' in S
export('alternative',S)
B={k:bb(q)for k,q in S.items()}
G={};rows=[]
def test(k,q,L,pool=S,exclude=()):
    b=bb(q);n=0;h=[]
    for t in pool:
        if t in exclude or not overlap(b,B[t]):continue
        n+=1;v=vol(q.intersect(S[t]))
        if v>1.e-5:h.append((t,round(v,4)))
    print(k,h[:2])
    rows.append(dict(label=L,id=k,against=len(pool)-len(exclude),broad_hits=n,clashes=len(h),details=str(h),release=0))
def route(dx,y,Z,r,B,a):
    # vertical tail, 90 degree +Y then tangent in Y. Rotated azimuth for comparative path
    z0=860
    p=cq.Workplane('YZ',origin=(dx,0,0)).moveTo(y,z0).lineTo(y,Z).radiusArc((y+B,Z+B),B).lineTo(y+B+20,Z+B).wire().val()
    return rz(cq.Workplane('XY',origin=(dx,y,z0)).circle(r).sweep(p).val(),a)
for angle in (0,90,180,270):
    for r in (3.0,5.25,6.5):
        q=route(0,0,982,r,42,angle)
        k='bend_%s_%s'%(angle,r)
        test(k,q,'R42');G[k]=q
# Pre-assembly of metallic cage with yoke and drive assumed held in a fixture. Crown and hat above.
pod={k:q for k,q in N.items() if k not in ('slinger_crown','hat','80H_V5_braked_envelope')}
for i,(x,y) in enumerate(station(55,4,45)):
    test('nut%d'%i,cz(x,y,690,859,7.5),'early below',pod,('tie%d'%i,'nut%d'%i))
    test('tie%d'%i,cz(x,y,959,1090,4.5),'early above',pod,('tie%d'%i,))
    test('insert%d'%i,cz(x,y,854,1069,2.5),'early shank',pod,('tie%d'%i,'nut%d'%i))
# Egress of embedded actuator below plate is a motion test strictly of envelope and hat as a pair
for dz in (0,-.2,-.8,-1.5,-2,-5,-10,-20,-42,-65,-80,-98,-120,-150):
 q=cq.Compound.makeCompound([N[t].translate((0,0,dz)) for t in ['hat','80H_V5_braked_envelope']])
 test('settle_%s'%dz,q,'seat actuator',pod)
 # trial alternative assembly through top of yoke BEFORE cage inserted
 if dz<0:test('trap_%s'%dz,q,'as axial withdrawal',S,('hat','80H_V5_braked_envelope','slinger_crown')+tuple('mount_M4_%s'%j for j in range(6)))
# Distinct displaced passage with axial 104 mm withdrawal centered on the plate
for dx in (0,.25,.50,1,2):
    for j in range(8):
        x=dx*math.cos(j*math.pi/4);y=dx*math.sin(j*math.pi/4)
        test('d%.2f_%s'%(dx,j),cz(x,y,863,875,41),'Y plate',{'yoke':N['yoke']})
save('entry',rows);save_cad('bend',G)
# Probe paths toward rotating flange. Actual annulus sections and separate outer surface challenge.
C=N['catch'];H=N['hat'];U=N['slinger_crown']
R=[]
for dz in (0,.45,.61,.80,-.45):
 for d in (.8,1.6,2):
    for name,r,z0 in [('internal',33.8,979.7+dz/2),('hem',44.7,959.40+dz/2),('under',44.7,963)]:
        q=cx(r,158,0,z0,d/2);u=U.translate((0,0,dz));h=H.translate((0,0,dz))
        v=[vol(q.intersect(n))for n in(C,u,h)]
        R.append(dict(target=name,dz=dz,d=d,fixed=v[0],moving_shield=v[1],hat=v[2],clear_line=int(v[0]+v[1]<1e-6),release=0))
 save('probe',R)
