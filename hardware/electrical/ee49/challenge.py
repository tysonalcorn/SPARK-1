"""Independent design challenges on the mission and service paths."""
from model import *
import itertools as it
pre=[]
for v,c,r in it.product([39,54.6,58.8],[.010,.050],[31.35,34.65]):
 p=v*v/r
 pre.append(dict(V=v,C_F=c,Ohms=r,I0=v/r,W0=p,pulse_J=.5*c*v*v,no_load99_s=-math.log(.01)*r*c,
    standby_limit_A=.01*v/r,short5s_J=p*5,bleed_2200_to5_s=2200*c*math.log(v/5),bleed_W=v*v/2200))
write('precharge',pre)
env={'chart':(1,.035,.25),'service':(.85,.035,.75),'cold':(.75,.06,2)}
# Extend withdrawal by 25% to check retained 20% at the *same peak* rather than adding nominal Ah to energy.
b=[]
for label,(health,r,sag) in env.items():
 for unit in ['G48','wide','reg','shield']:
    for s in summary:
        if s['tag']!=unit or s['upper']!='split95'or s['mode']!='stress'or s['condition']!=label or s['Rph']!=.24 or s['uncompleted']:continue
        for challenge in [0,24]:
            p=next(a['DCW']for a in load if a['model']=='rigid-bound'and float(a['offset'])==challenge and float(a['drag'])==(.07 if challenge else .055) and a['Rphase']==.24 and float(a['h'])==6.35)
            db=p+12*(unit=='shield')+(9+(p-160)/9)*(unit=='reg')
            # regulated L26 sensitivity plus supervision and HC, independently of D.
            ub=(242+95)/.82+12.4/.8+129.94871795/.81+67.5+13
            for f in [1,1.25]:
                ui,uv=screen('U',s['U']*f,ub,health,sag,r);uv-=.14
                di,dv=screen('D' if unit=='wide'else'U',s['D']*f,db,health,sag,r)
                good=int(min(uv,dv)>=40 and (dv>=42 or unit!='reg')and di<=22.5 and ui<=22.5)
                b.append(dict(unit=unit,condition=label,route=s['route'],legs=s['legs'],offset=challenge,depth=f,upper_need_Ah=s['U']*f,drive_need_Ah=s['D']*f,
                  demand_UW=ub,demand_DW=db,Uamp=ui if ui else '',Uweak_V=uv if ui else '',Damp=di if di else '',Dweak_V=dv if di else '',peak_screen=good,
                  charge_gate=int(max(s['U'],s['D'])<=15.6),trace_gate=s['within']))
write('reserve',b)
# Hard bus cutoff does not imply wheel torque. See separate shaft demand.
c=[]
for k in ['U','D']:
 for label,(hh,rr,ss) in env.items():
    for q,p in it.product([13,15.6,18],[550.99,833.57,917.41,1011.50,1115.11]):
        i,v=screen(k,q,p,hh,ss,rr)
        c.append(dict(pack=k,condition=label,Ah=q,W=p,A=i,V=v,margin22p5=22.5-i,connector_plus_wire_heat_W=i*i*rr,UV_headroom=v-40))
write('fault_heat',c)
# Relative to G48, retain gross hardware allowance for prior D/U harness and pads. No shedding optimistic mass.
mass=rows('mass')[0]
amt=float(mass['kg']);x,y,z0=[float(mass[k])for k in 'xyz']
coords={a['id']:list(map(float,a['aabb'].split()))for a in read(O/'D49.csv')}
q=[]
for item in read(O/'bracket_delta.csv'):
 a=coords[item['id']];q.append((float(item['kg']),*[(a[i]+a[i+3])/2 for i in range(3)]))
cur=[]
for title,sens in [('G48',[]),('reserve_D49',q),('D49_extra48',q+[(1.19,0,0,480)]),('D49_extra48_and_SD_packing_proxy',q+[(1.19,0,0,480),(1.94,0,0,500)])]:
 new=amt+sum(t[0]for t in sens)
 p=[(amt*z1+sum(t[i+1]*t[0]for t in sens))/new for i,z1 in enumerate([x,y,z0])]
 cur.append(dict(item=title,kg=new,x=p[0],y=p[1],z=p[2],headroom110=110-new,margin=22.5-833.57/40*new/amt))
write('mass_review',cur)
print(cur)
