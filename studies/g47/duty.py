# SPDX-License-Identifier: MIT
from loadcase import *
def duty():
    parked=data('mass')[0];G=g*float(parked['kg']);x=float(parked['x']);y=float(parked['y'])
    trials=[]; hold=[]
    for reaction in ['elastic','rigid']:
        L=.5+(x+13)/378;W=.5-y/472
        p=max(coeff(x,y)) if reaction=='elastic' else min(L,W)
        f=np.array([p,L-p,W-p,1-L-W+p])
        for height in (0,3,6.35):
            for paired in [1,2]:
                arm=(135*height-height**2)**.5/1e3
                T=1.5*G*arm*f;T[paired:]=0
                T[0]+=1.5*G*.055*R
                phase=T*(19/23.6)
                # Diagnostic lower-complexity DC model. Not measured winding resistance or Iq.
                for rpm,rphase in product([.03,.06],[.04,.12,.24]):
                    shaft=sum(T)*rpm/R
                    copper=3*(phase@phase)*rphase
                    Wbus=(shaft+copper)/.90+150
                    A=.15;V=42-.2
                    disc=V*V-4*A*Wbus
                    v=(V+max(disc,0)**.5)/2
                    I=(V-v)/A
                    trials.append(dict(bound=reaction,h=height,engaged=paired,speed=rpm,ohm=rphase,p=p,Nm=T[0],phase_proxy=phase[0],
                        shaft=shaft,copper=copper,DC_W=Wbus,OC_req_40=40+.2+.15*Wbus/40,
                        current=I if disc>=0 else '',bus=v if disc>=0 else '',DC_screen=int(disc>=0 and v>=40 and I<=40 and Wbus<=2000),
                        torque_screen=int(T[0]<=23.6),phase_allowable_R=(.9*(40*(42-40-.2)/.15-150)-shaft)/(3*phase@phase)))
    save('crawl',trials)
    # E-stop sensitivity, not a qualification of brake capacity at speed.
    for mu,v in product([.35,.60],[.03,.06]):
        z=float(parked['z']);Izz=G/g*.18**2; n=G*mu
        for s in [-1,1]:
            ratio=.5+s*y/472
            F=n*ratio
            yaw=F*abs(s*236-y)/1000
            delay=.05
            t=min(delay,v/(F/(G/g)+yaw*abs(s*236-y)/1000/Izz))
            w=t*yaw/Izz
            hold.append(dict(mu=mu,speed=v,side=s,adhesion_N=F,W_brake_limit_N=75/R,tyre_max_torque=G*mu*max(coeff(x,y))*R,
             yaw=yaw,saturation_ms=t*1000,spin_deg_s=degrees(w),yaw50=degrees(w*(.05-t/2)),
             fall_line_g=(176-x)/z,both_stop_ideal_mm=1000*(v*delay+v**2/(2*g*mu)),
             tail_normal_fraction=.5-(x+13+mu*z)/378,tail_lift=int((176-x)/z<=mu)))
    save('brake_step',hold)
def fixture():
    tab=[]
    for tilt,shift,roll,pitch in product((0,.25,.5,1),(.15,.5,1.25),(0,.1,.25),(0,.10)):
        a=radians(tilt)
        dx=212.5*(cos(a)-1)+75*sin(a)+shift
        # At transfer overlap, the bed sets the datum at the lowest tray corner.
        rise=425*abs(sin(radians(roll)))+150*abs(sin(radians(pitch)))
        for stack in [.10,.35]:
            tab.append(dict(yaw=tilt,shift=shift,roll=roll,pitch=pitch,stack=stack,side=2-dx,overlap=3-dx,
             headspace=1.25-stack-rise,delta_h=.25-stack,clear=int(dx<2 and 1.25-stack>rise and .25>=stack)))
    save('service_stack',tab)
    rows=[]
    for pair in [1,2]:
        for r in data('transfer')[:1]:
            m=float(r['kg']);F=m*4.5*g/pair;L=178;E=69000;J=24*20**3/12
            rows.append(dict(live=pair,required=F,EI=E*J,deflection=F*L**3/(48*E*J),
              bending=F*L*10/(4*J),lateral_hold=m*1.5*3*g,eachM6N=m*1.5*3*g/pair,
              catch_J=m*g*.00075,bolts_per_tie=2,edge_to_hole=1.0,cs_head_overhang=.7))
    save('receiver_needs',rows)
def alternative():
    # EE48 interface under review: new pack gauges only, no invented leads.
    pack={
       'G47_A':cub(-166,134,180,320,220,300),
       '14S_D0':cub(-173,161,173,327,220,299),
       'Grin_upright':cub(-176,194,205.5,294.5,220,357),
       'Grin_turned':cub(-176,194,181.5,318.5,220,309)}
    assembly('alternates',pack)
    ref=read_gauge('lower')|read_gauge('draw_lugs')
    del ref['D0pack']
    rec=[]
    for k,b in pack.items():compare(k,{k:b},ref,rec)
    save('alternate_contacts',rec)
    test=[]
    for tag,sign in [('D',1),('U',-1)]:
        local={k:flip(t,sign)for k,t in ref.items()if k not in (tag+'0SB50',tag+'0XT60',tag+'fore_cover',tag+'aft_cover')and not k.startswith(tag+'lid_M4')}
        for name,gauge in {'connector':cub(145,237,280,480,216,278),'insulated':cub(142,240,277,483,213,281)}.items():
            compare(tag+name,{name:gauge},local,test)
    save('disconnect',test)
if __name__=='__main__':duty();fixture();alternative()
