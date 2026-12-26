"""Mechanical and thermal sensitivities. Values are analytical assumptions for review."""
import csv,math
from itertools import product
def read(f):return list(csv.DictReader(open(f+'.csv')))
def save(n,x):
    with open(n+'.csv','w')as f:
        w=csv.DictWriter(f,list(x[0]),lineterminator='\n');w.writeheader();w.writerows(x)
mr=read('mass');a={r['id']:r['group']for r in read('L21-mass')}
v=[r for r in mr if r['scope'] not in ('workholding','bench')]
b=[r for r in mr if r['scope'] in ('common','bench')]
m=[r for r in v if r['scope']=='vehicle rotating'or a.get(r['id']) in ('upper','spinning crown')or r['id'].startswith('split')]
def calc(x):
    kg=sum(float(q['grams'])/1000 for q in x)
    lo,hi=[sum(float(q['grams'])*(float(q['bounds'].split()[i])-300)/1e6 for q in x) for i in [2,5]]
    return kg,lo,hi
data=[]
for name,x in [('table',b),('vehicle',v),('upper and rotor',m),('full motor and bearing charged to moving set',m+[r for r in v if r['material']=='reserve'])]:
    kg,lo,hi=calc(x)
    data.append(dict(case=name,n=len(x),kg=kg,low_kgm=lo,high_kgm=hi,zlo=300+1000*lo/kg,zhi=300+1000*hi/kg,release=0))
save('head-limits',data)
print('mass',[(r['case'],round(r['kg'],5),round(r['zhi'],2)) for r in data])
arm=read('trade')
old=read('s43-ownership')
kg0=sum(float(r['neck_g'])/1000 for r in old)+.063
lo0,hi0=[sum(float(r['neck_g'])*(float(r[z])-300)/1e6 for r in old)+.063*.65 for z in ['z_min','z_max']]
assert abs(kg0-7.23254)<.0001
mg,lo,hi=calc(v)
print('S43 ownership including 63g motor leads',kg0,lo0,hi0,'now',mg,lo,hi)
h=[]
for r in read('g43-hermes'):
    if r['head']!='L21' or float(r['cut_at_940_kg'])or float(r['unallocated_kg'])!=10 or float(r['z_mm'])!=460 or float(r['additional_control_kg']):continue
    for reserve,pos in [(0,920),(.25,920),(.5,920),(1,920),(1.5,975)]:
        p=r['pack']
        for p1,dp in [(p,0)]:
            kg=float(r['total_kg'])-kg0+mg+reserve+dp
            l=float(r['low_kgm'])-lo0+lo+reserve*(pos-300)/1000+dp*.16
            u=float(r['high_kgm'])-hi0+hi+reserve*(pos-300)/1000+dp*.16
            lim=(300-103)*60/1000
            row=dict(pack=p1,battery_z=460,load=float(r['carried_kg']),extra=reserve,extra_z=pos,total=kg,head=mg+reserve,saving_v_L20=float(arm[0]['kg'])-mg-reserve,minimum_z=300+(l-lim)*1000/kg,maximum_z=300+(u-lim)*1000/kg,bare_ceiling=300-u*1000/60,extra_cut940=max(0,(u-lim)/.64),excess_kgm=u-lim,release=0)
            h.append(row)
            if row['load']==.5 and p1!='N50'and reserve in [0,.5]:print(p1,reserve,[round(row[k],5)for k in ['head','total','minimum_z','maximum_z','bare_ceiling','extra_cut940']])
save('hermes',h)
s=[]
for part,d,D,c,c0,g in [('CRBS808VUU',80,96,8790,15500,122),('CRBS808AUU',80,96,6130,9590,122),('CRBHV6013AUUC1',60,90,18800,24300,330),('CRBF3515ATUU',35,95,17300,20900,660)]:
    for kg,az,z_cg in product([3.8,4.3,5.5],[4.5,5.5],[1086.5,1130]):
        fr=4.5*math.sqrt(2)*9.80665*kg;fa=az*9.80665*kg;e=50*math.sqrt(2)
        M=fr*(z_cg-968.2)+fa*e
        E=fr+2*M/((D+d)/2)
        assert fa/E<1.5
        p0=E+.44*fa;p=E+.45*fa
        fs=c0/(3*p0)
        s.append(dict(part=part,grams=g,C=c,C0=c0,kg=kg,z_cg=z_cg,axial_g=az,radial_N=fr,axial_N=fa,M_Nm=M/1000,yaw_Nm=fr*e/1000,P0=p0,P=p,fs=fs,kg_at_fs3=fs*kg/3,release=0))
        if az==5.5 and kg==3.8:print(part,z_cg,round(fs,4),round(fs*kg/3,4),round(M/1000,3))
save('bearing',s)
loss=[]
for temp,kin,rscale in product([25,85,155],[1,.9],[1,1.1]):
    k=(.301 if temp==25 else .269)*kin
    Irms=1.65/k;R=.55*(1+.00393*(temp-25))*rscale
    w=1.5*Irms**2*R
    loss.append(dict(T=temp,Kt=k,R_scale=rscale,Arms=Irms,Rll=R,winding_W=w,Wh_if_20pct_3h=.6*w,release=0))
save('thermal',loss)
print('loss',[(round(x['Arms'],3),round(x['winding_W'],3))for x in loss if x['T']==155])
# Static eccentric, externally applied bench challenge and residual tension. Foundation, prying and proof capacity unknown.
o=[]
for poke in [0,20,50]:
    for zones,N,arm,z0,kg in [('grid',4,125,865,calc(b)[0]),('site',4,225,852,calc(b)[0]+3.131881424),('spacers',6,59*math.sqrt(3),873,calc(b)[0]),('crown',6,30*math.sqrt(3),980.7,calc(m)[0])]:
        M=kg*9.80665*.070711+poke*(1219.2-z0)/1000
        T=M*1000/arm
        o.append(dict(zone=zones,N=N,estimated_kg=kg,tip_N=poke,arm_mm=arm,M_Nm=M,single_far_bolt_N=T,release=0))
save('foundation',o)
j=[]
for interface,x,y,allowance in [('bench',62.5,112.5,.55),('rear',72,125,.3),('front',62,125,.3),('case',59,0,.35),('stay',76,111,.35),('crown',30,0,.15)]:
    for pos,deg in [(.05,.02),(.10,.04),(.15,.10),(.35,.1),(.35,.25)]:
        arc=2*math.hypot(x,y)*math.sin(math.radians(deg)/2)
        j.append(dict(interface=interface,translation=pos,angle=deg,nominal_radial=allowance,arc=arc,left=allowance-pos-arc,release=0))
save('datum',j)
