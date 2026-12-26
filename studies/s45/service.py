# SPDX-License-Identifier: MIT
from common import *
from kit import b,c
D=load((out/'joint.zip').read_bytes())
B={k:bbox(s)for k,s in D.items()}
S45=load((out/'panel.zip').read_bytes())
tests=[];pairs=[]
def check(group,k,v,hitset,cut=.001):
    a=bbox(v);n=0;fail=[];vm=0
    for j in hitset:
        if j==k or not near(a,B[j]):continue
        n+=1;u=common(v,D[j]);vm=max(vm,u)
        if u>cut:fail.append(j)
        pairs.append([group,k,j,round(u,6)])
    tests.append([group,k,len(hitset),n,len(fail),' '.join(fail),round(vm,6)])
def turn(v,angle,x):return v.rotate((0,0,303),(1,0,303),angle).translate((x,0,0))
for s in (1,-1):
    k='cowl_'+str(s);mate='cowl_'+str(-s)
    for ang in (-1.8,-.65,0,.65,1.8):
        for x in (0,20,90):check('seam %g at %g'%(ang,x),k,turn(D[k],ang,x),[mate])
    for z in (259,374):
        bolt='cowl_M4x55_%d_%d'%(s,z)
        check('cowl driver',bolt,c(273,s*65,z,16,150),D)
        for shift in (.41,.55,.71):
            check('cowl shift %.2f'%shift,k,D[k].translate((0,s*shift,0)),[bolt])
    A=[j for j in D if not j.startswith(('cowl_M4','tube_'))]
    for x in [1,12,30,65,95,140,250]:
        check('cowl straight %g'%x,k,D[k].translate((x,0,0)),A)
for k in S45:
    if '_U2_' not in k:continue
    a=D[k].intersect(b(-190,-180,889.0001,190,180,920))
    posts=[n for n in D if n.startswith(('N9_','G2_','G28_R','R9_'))or '-R9_'in n or n in S45]
    # New projection only. Body-level fastener access is not inferred.
    for x in [0,2,15,55,110,165,240]:
        check('ledge straight %g'%x,k,a.translate((x if 'front'in k else -x,0,0)),posts)
for i,y in zip([1847,1850,1853],[-308,-216,-140]):
    k=f'bezel_M3_{i}';check('tray driver',k,c(345.1,y,445,5.5,125),D)
for x in (1,8,28,50,86,145):
    check('tray return %g'%x,'trim_tray',D['trim_tray'].translate((x,0,0)),[k for k in D if not k.startswith('bezel_M3_')])
for i in (115,223):
    for s in (1,-1):
        k=f'bezel_arm_M3_{i}_{s}';p=D[k].Center()
        check('forearm slim driver',k,c(p.x,-346,p.z,4,105.5,(0,1,0)),D)
for x in (-166,150):
    for y in (-171,171):
        check('caster R88',str((x,y)),c(x,y,0,176,137,(0,0,1)),[k for k in D if not k.startswith('W45_')])
wr('access','test id against close hits hit_ids worst_mm3',tests)
wr('access-pairs','test id target mm3',pairs)
print(len(tests),len(pairs),'failures',[(i[0],i[1],i[5][:46])for i in tests if i[4]],flush=True)

