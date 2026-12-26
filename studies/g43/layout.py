# SPDX-License-Identifier: MIT
"""Passive mass and volume allocation only, to decide whether detailed chassis CAD is warranted."""
from common import *
from itertools import product
def run(out):
    out=Path(out)
    data={r['group']:r for r in read((out/'installed.csv').read_bytes())}
    P=lambda k:float(data[k]['kg'])
    B=lambda k,b:float(data[k][b])
    W=26.9*.45359237
    coords=[(-12.6,-265.8,1.17),(-145.725,-273.7,.8),(154.642,-267.9,.38)]
    assert abs(sum(u[2]for u in coords)-P('bare-drives'))<1e-6
    samples=[]; pairs=[]
    for called,p,x,y,z in [('N40',11.1,300,171,144),('N50',13.8,298,206,145),('N60',16.6,313,247,148)]:
        for rot in [0,1]:
            l,d=(y,x)if rot else (x,y)
            sep=l/2+20+168/2
            px=-W*sep/(p+W);tx=sep+px
            assert abs(px*p+tx*W)<1e-6
            need_x=2*max(-px+l/2,tx+84)+40
            need_y=max(d,261)+40
            pairs.append(dict(payload=called,rotated=rot,payload_x=px,drive_x=tx,outer_clear_X=need_x,outer_clear_Y=need_y,pack_top=150+z,drive_top=362,reserved_H=250,x_left_in_630=630-need_x,y_left_in_580=580-need_y,y_left_in_230=230-need_y,left_per_side_after_20_post=(580-need_y-40)/2))
            if rot:continue
            for ch,df,extra,additional_y,additional_x,b in product([6,12,18],[1,1.1],[0,5,10,20,30],[-100,-200],[-100,100],['z0','z1']):
                # Flat lower deck load proxy only. Quantify, do not move S43 parts.
                masses=[(14.6*df,0,0,62.5),(1.4,0,0,62.5),(ch,0,0,130),(W,tx,0,256),(p,px,0,150+z/2),
                        (P('adapter'),0,0,141.5),(P('posts'),0,0,B('posts',b)),
                        (4*(411-135)*.0247*.45359237/25.4,0,0,286),(P('neck'),0,0,B('neck',b)),(P('skin-frame'),0,0,B('skin-frame',b)),
                        (extra,additional_x,additional_y,800)]
                masses.extend((u,x,y,B('bare-drives',b))for x,y,u in coords)
                M=sum(q[0]for q in masses)
                xg,yg,zg=[sum(q[0]*q[j]for q in masses)/M for j in (1,2,3)]
                required=abs(xg)+zg*.30/9.80665
                # Both casters trail by 36. This is for straight travel only.
                fwd=(required+.35*241)/410;back=.35-fwd
                minF=(-required+.35*241)/410
                low_tire=.5*(.65-abs(yg)/240)
                samples.append(dict(payload=called,chassis=ch,drive_factor=df,extra=extra,extra_y=additional_y,extra_x=additional_x,bound=b,kg=M,x_cg=xg,y_cg=yg,z_cg=zg,offset_during_stop=required,f=.35-back,r=back,min_support=min(back,minF,low_tire),gross=int(M<=110),inside_previous_static_grid=int(M<=110 and abs(xg)<=38 and abs(yg)<=50 and zg<=550)))
    write(out,'compartment',pairs)
    write(out,'bodies',samples)
    cases=[]
    for j,q in enumerate(samples):
        if q['payload']!='N60':continue
        W=q['kg']*9.80665
        z=q['z_cg']/1000;yg=q['y_cg']/1000
        for frac in [.55,.65,.75]:
            mins=[];ideal=[];ramp=[];errs=[]
            for e1,e2,acc in product(range(0,360,90),range(0,360,90),[-.30,.30]):
                xf=.205+.036*math.cos(math.radians(e1));xr=-.205+.036*math.cos(math.radians(e2))
                yf=.036*math.sin(math.radians(e1));yr=.036*math.sin(math.radians(e2))
                xe=q['x_cg']/1000+acc*z/9.80665
                f=(xe-xr*(1-frac))/(xf-xr);a=1-frac-f
                l=(frac+(yg-f*yf-a*yr)/.24)/2;r=frac-l
                assert abs(xe-f*xf-a*xr)<1e-8 and abs(yg-f*yf-a*yr-.24*(l-r))<1e-8
                mins.append(min(f,a,l,r))
                # Positive applied longitudinal force split to eliminate yaw when both remain.
                stop=1.5*q['kg']*(.30+.01*9.80665)
                pl=stop*(.24+yg)/.48;pr=stop-pl
                ideal.append(max(pl/(W*l),pr/(W*r)))
                errs.append(stop/1.5*(.24+abs(yg)))
                # Independent pass over a centred fore/aft caster lip. Quasistatic demand under the sampled preload only.
                lip=.00635;arm=math.sqrt(2*.05*lip-lip*lip)/(.05-lip)
                ramp.append(.75*(.055+max(f,a)*arm)/min(l,r))
            cases.append(dict(sample=j,extra=q['extra'],ch=q['chassis'],df=q['drive_factor'],driven=frac,gross=q['kg'],n=len(mins),min_fraction=min(mins),max_mu_stop=max(ideal),max_unbalanced_Nm=max(errs),max_mu_caster=max(ramp),flat_count=sum(u>=.03 and v<=.35 for u,v in zip(mins,ideal)),paired_lip_count=sum(u>=.03 and v<=.35 and w<=.35 for u,v,w in zip(mins,ideal,ramp))))
    write(out,'support_match',cases)
if __name__=='__main__':run(sys.argv[1])

