from base import *
from itertools import product
def tab(k):return read(O/(k+'.csv'))
span=[];en=[];thermal=[]
# Compare actual length and section with edge allowances from the full review carrier. No CG credit for thinner panels.
for W in [630,650,674,700,714.4]:
 for name,dim,kg,usd,cap in [('B52',(330,150,75),6.5,639.99,30),('B48',(295,135,75),6,649.99,30),('C20',(300,105,75),4.5,539.99,20),('DP9',(370,137,89),5.38,707.5,19.8)]:
    l,b,h=dim
    for orient in ['flat','edge']:
        w,t=(b,h)if orient=='flat'else(h,b)
        # D0 has inboard body to inner battery inset 8mm and outside reserve 29.2, gauge includes tolerance.
        span.append(dict(width=W,pack=name,orient=orient,length=l,cross=w,high=t,kg=kg,USD=usd,
          y_margin=W/2-178-29.2-w,z_margin=317-222-t-2-5-3-4,x_margin_same_lead=330-l,min_width=2*(178+w+29.2),
          Ah60=.60*cap,Ah52=.52*cap,conditional_clear=int(W/2>=178+29.2+w-1e-6 and t<=81 and l<=330)))
for q in tab('mission'):
 if q['source']!='B52'or q['load']!='rigid':continue
 for pack,D,U,delta,deltaUSD in [('C20_pair',20,20,-3.5,-210),('wide',30,30,0,0)]:
    u,d=[float(q[h])for h in ('U_Ah','D_Ah')]
    en.append(dict(pair=pack,Rph=q['Rph'],mode=q['mode'],route=q['route'],legs=q['legs'],pack_delta_kg=delta,delta_USD=deltaUSD,
      U_margin=.6*U-u,D_margin=.6*D-d,minsafety_Ah=min(.52*U-u,.52*D-d),capacity_each_at52pct=max(u,d)/.52,
      screen=int(u<=.60*U and d<=.60*D),prior_to_peak_and_fit=1))
for q in tab('legs'):
 if q['source']!='B52'or q['load']!='rigid':continue
 h=float(q['minutes'])/60
 for s in ['U','D']:
    heat=float(q[s+'_path_heat_Wh'])/h
    rms=(heat/.15)**.5
    thermal.append(dict(island=s,route=q['route'],legs=q['legs'],j=q['j'],mode=q['mode'],Rph=q['Rph'],I_RMS=rms,path_mean_W=heat,
       lead_mean_W=.008*rms**2,dropper_mean_W=.2*float(q[s+'A'])/h,thermal_resistance_for_20K=20/heat if heat else ''))
write('width',span);write('choices',en);write('heat',thermal)
# Source crossover burden. Comparator below holds both supplies at the SAME 46 V open loop to remove voltage-only bias.
for q in span:
 if q['width']==630 and q['orient']=='flat':print(q['pack'],q['y_margin'],q['z_margin'])
# Mass and moments reported for L25 by numerical replacement only.
y=[]
for v in tab('vehicle'):
 if float(v['hub_credit']):continue
 for aux in [0,1.19]:
    b=float(v['kg']);m=b-1.40040451424+.35+aux
    y.append(dict(pose=v['pose'],comparison_kg=aux,total_kg=m,z=(b*float(v['z'])-1.40040451424*915.14885+.35*930+aux*400)/m,margin110=110-m))
write('alt_mass',y)
