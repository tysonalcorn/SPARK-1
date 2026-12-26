# SPDX-License-Identifier: MIT
"""Physical load-sharing requirement, phase/thermal sensitivity and route budget."""
from loads import *
def studies():
    boundary=[];dc=[];stops=[];warm=[]
    for v in data('mass')[:5]:
        m=float(v['kg']);x=float(v['x']);y=float(v['y']);z=float(v['z'])
        for bias,drag,h,span in product([0,24],[.055,.07],[3,6.35],[0,31.75]):
            L=.5+(x+13+bias)/378;W=.5+(abs(y)+bias)/472
            f=L*W
            a=h+67.5-(67.5**2-(span/2)**2)**.5
            r=(135*a-a*a)**.5/1000
            cap=(23.6/(m*g*1.5)-drag*.0675)/r
            low=max(0,L+W-1,L-cap,W-cap)
            high=min(L,W,cap,cap+L+W-1)
            elastic=(L+W-.5)/2
            kmax=max(0,4*m*g*min(high-elastic,elastic-low)/a)
            boundary.append(dict(pose=v['pose'],bias=bias,drag=drag,h=h,gap=span,effective=a,front=L,right=W,
             bilinear=f,flat_uniform=elastic,concentrated=min(L,W),possible_min=low,possible_max=high,cap=cap,
             rigidNm=(min(L,W)*r+drag*.0675)*1.5*m*g,max_uniform_Nmm=kmax,stroke_mm=m*g*elastic/kmax if kmax>0 else '',exists=int(high>=low)))
        if v['pose']!='park':continue
        for t in data('lip'):
            if t['pose']!='park' or t['shift']!='0' or t['drag']!='0.055':continue
            T=float(t['Nm']);i=T*19/23.6
            for phase,(V,res,cap) in product((.04,.12,.24),[(42,.15,40),(44,.22,40),(46,.15,40)]):
                P=150+(T*.06/.0675+3*phase*i*i)/.9
                bus=(V-.2+max(0,(V-.2)**2-4*res*P)**.5)/2
                dc.append(dict(load=t['model'],lip=t['h'],Nm=T,Rph=phase,phase=i,open=V,R=res,DC_W=P,voltage=bus,I=P/bus,
                    static_limits=int(bus>=cap and P<=2000 and T<=23.6 and P/bus<40)))
        for mu in [.35,.6]:
            for side in [-1,1]:
                F=mu*m*g*(.5+side*y/472);tor=F*abs(side*236-y)/1000
                d=.06/(F/m+tor*abs(side*236-y)/1000/(m*.18**2));spin=tor*d/(m*.18**2)
                stops.append(dict(mu=mu,side=side,N=F,yaw=tor,ms=1000*d,spin=degrees(spin),deg50=degrees(spin*(.05-d/2)),tip=(176-x)/z,room=(176-x)-mu*z))
    for task,T in [('tray250',23.5),('level500',32.92),('button',20.25),('pull',28.99),('hard',33.82)]:
        for eta in [.52,.70]:
            amps=T/(.118*101*eta)
            warm.append(dict(task=task,T=T,rating19=50-T,rating30=25-T,efficiency=eta,current=amps,loss_simple=.38*amps**2,mean_arrest=T*6,peak_margin=102-T*6))
    for n,w in [('distribution',boundary),('dc',dc),('stop',stops),('arm',warm)]:save(n,w)
if __name__=='__main__':studies()
