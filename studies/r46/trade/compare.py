"""SPARK-1 R46 trade study. Run python3 -B compare.py beside moments.csv. No network or equipment."""
from pathlib import Path
import csv, math, hashlib
P=Path(__file__).resolve().parent
def export(name,heading,rows):
    with (P/(name+'.csv')).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(heading.split()+['release'])
        for row in rows:
            w.writerow([round(x,7) if isinstance(x,float) else x for x in row]+[0])
def stats(items):
    return [sum(float(i['mass_kg']) for i in items)]+[sum(float(i['mass_kg'])*(float(i[level+'_z_mm'])-300)/1000 for i in items) for level in ('low','high')]
parts=list(csv.DictReader((P/'moments.csv').read_text().splitlines()))
assert len(parts)==1100
dry,minM,maxM=stats(parts)
assert abs(dry-19.96478205)<1e-6
export('ledger','group count kg moment_low_kgm_about_300mm moment_high_kgm_about_300mm',[[g,len(q),*stats(q)] for g in ['head','arm','adapter','frame','dry'] for q in [[i for i in parts if g=='dry' or i['group']==g]]])
# This proxy applies the same upper inventory at the same global heights to every base,
# including a placeholder rail adapter. No interchangeable mechanical interface implied.
packs={'N40':(11.1,1920,839.99),'N50':(13.8,2400,889.99),'N60':(16.6,2880,1239.99)}
# base kg, rating, nameplate Wh and W trend if given, published endurance
bases={'MP400':(70,100,1200,None,10),'Apollo2':(40,80,24*29.4,45,14),'Hermes48':(60,50,44.8*29.4,62,16)}
# EE42 high-use events from R46, seconds. A split deliberately adds overhead.
def phases(k=None,hold=True,last=True):
    split=k is not None
    rooms,r,rev=(12,2,k) if split else (24,3,6)
    n=rooms+rev
    total=132.722353/.90+10
    export=(848*480*4*15+160000+20000)*1.15*(24*210+6*180)/60e6
    return [('roll',60*rooms+36*n+180*r+480+480*split,total),
            ('scan',150*rooms+180*rev,total+20/.90),
            ('door',2*n*4726.852/60,total+14/.90+117.888589),
            ('idle',300+120*(split and last)+10*n+60*rooms+820*r+1800*hold+300,total),
            ('contact',60*n+100*r,total+14/.90+117.888589),
            ('restart',30*(3*n+7*r+2*split),230),
            ('start',180,160),
            ('export',last*export+120,70)]
# Assumed 42 V OCV. Lower-loss branch includes a separate 1 W local load.
def integrate(events,better=True,saving=0):
    R,drop,aux=(.15,.2,1) if better else (.35,1,0)
    wh=sec=active=0
    vmin=42
    for key,s,p in events:
        p+=10+aux-(saving if key in ('roll','scan','door','idle','contact') else 0)
        V=(42-drop+math.sqrt((42-drop)**2-4*R*p))/2
        wh+=42*p*s/(V*3600)
        vmin=min(vmin,V)
        sec+=s
        active+=s*(key not in ('idle','export'))
    return sec/60,active/3600,wh,vmin
mins,active,Wh,vmin=integrate(phases())
assert abs(Wh-1634.19)<.01 and abs(mins-469.37856)<.001
print('Continuous minutes, active h, Wh and V at target',mins,active,Wh,vmin)
print('As inherited ',integrate(phases(),False))
out=[]
for id,(mass,rating,nom,W,hours) in bases.items():
    dispatch=.6*nom
    out.append((id,mass,rating,nom,dispatch,dispatch/(mins/60),W,dispatch-W*mins/60 if W else None,.60*hours))
export('base','base base_kg nominal_load_kg nominal_Wh available_Wh limit_average_W catalog_W_if_known catalog_W_residual_Wh runtime_proxy_h',out)
out=[]
for id,(mass,rating,nom,W,hours) in bases.items():
    for p,(battery,capacity,cost) in packs.items():
        z={'N40':552,'N50':552.5,'N60':554}[p]
        gross=mass+dry+battery
        for rest in (0,10,15):
            # Remainder at Z450 and battery with the bottom at Z480 are conditional planning allocations.
            # CG=300 only a project comparison for models other than Apollo 2.0.
            other=(z-300)/1000*battery+(.45-.30)*rest
            low=minM+other
            high=maxM+other
            out.append([id,p,battery,cost,z,rest,gross+rest,110-gross-rest,rating-dry-battery-rest,capacity*.6-Wh,low,high,300-1000*high/mass,300-1000*low/mass,300+(1000*low-mass*200)/(gross+rest),300+(1000*high-mass*200)/(gross+rest)])
export('matrix','base pack pack_kg historical_pack_USD z_casemid_mm remainder_assumed_kg gross_kg to_110_kg to_rated_kg payload_margin_Wh above300_low_kgm above300_high_kgm base_z_max_conservative_mm base_z_max_optimistic_mm z_at_base100_lo_mm z_at_base100_hi_mm',out)
out=[]
for better in (True,False):
    for k in range(7):
        for wait in (True,False):
            a,b=[integrate(ev,better) for ev in [phases(k,wait,False),phases(6-k,not wait,True)]]
            out.append([int(better),k,int(wait),a[0],b[0],a[2],b[2],min(a[3],b[3]),.6*1920-max(a[2],b[2]),a[0]+b[0],.6*44.8*29.4-62*(a[0]+b[0])/60])
    print('Lower loss?',better,'worst split, minimum volts, minutes, 62W base margin (no restoration)',*[round(min(r[i] for r in out[-14:]),4) for i in (8,7,9,10)])
export('split','target_losses first_revisits first_extra_wait t1_min t2_min Wh1 Wh2 min_V worst_N40_margin_Wh elapsed_min Hermes_remainder_without_restoration_Wh',out)
assert abs(min(r[8]for r in out[-14:])+1.082)<.01
out=[]
for pack,(m,C,c) in packs.items():
    lo,hi=0,140
    for _ in range(55):
        s=(lo+hi)/2
        if integrate(phases(),True,s)[2]<=C*.6:hi=s
        else:lo=s
    out.append([pack,C,C*.6,C*.6-Wh,hi,integrate(phases(),True,hi)[3]])
    print(pack,'required saving on mission phases, W',round(hi,5))
export('demand','pack nominal_Wh dispatch_Wh margin_target_Wh saving_on_task_phases_W min_V_after',out)
print('Maximum weighted payload demand W, target avg',.6*2880/(mins/60),Wh/(mins/60))
print('Hours affected by savings',sum(s/3600 for key,s,p in phases() if key in ('roll','scan','door','idle','contact')))
# Sensitivity to height without changing 48-inch outer profile. Hermes body H357 excludes controller.
# Z100 is an illustrative unknown for Hermes, the nominal specification for Apollo 2.0 only.
out=[]
for p,z in [('N40',552),('N40',460),('N50',552.5),('N50',460),('N60',554),('N60',636.5),('N60',460)]:
    m=packs[p][0]
    for other in (10,15):
        for remove in (0,3.5):
            hi=maxM+(z-300)*.001*m+.150*other-.640*remove
            lo=hi-maxM+minM
            gross=60+dry+m+other-remove
            out.append([p,z,other,remove,gross,110-gross,lo,hi,300-1000*hi/60,300+1000*(hi-12)/gross,max(0,(hi-12)/.64)])
export('redesign','pack z_mm assumed_other_kg kg_removed_at_940 gross_kg to_110_kg low_kgm high_kgm required_max_bare_z_mm high_z_if_base100_mm further_head_reduction_kg_if_base100',out)
for r in out:
    if r[2]==10 and r[0]=='N60':print(r[0],[round(x,3) for x in r[1:]])
# Carried 500 g at shoulder height, vertical moment only. Movement, force and arrest excluded.
out=[]
for pack,(kg,C,cost) in packs.items():
    for misc in (10,15):
        for z0 in (85,100,120):
            for load in (0,.50):
                other=maxM+.160*kg+.150*misc+.630*load
                allowance=60*(300-z0)/1000
                cut=max(0,(other-allowance)/.640)
                total=60+dry+kg+misc+load-3.5
                max_z0=300-1000*(other-.640*3.5)/60
                final_z=300+1000*(other-.640*3.5-allowance)/total
                out.append([pack,misc,z0,load,cut,total,max_z0,final_z])
export('carried','pack misc_kg base_z_assumption_mm object_kg cut_needed_at940_kg gross_after3p5_kg max_base_z_after3p5_mm total_z_after3p5_mm',out)
print('No qualifying test, use or purchase. All release flags remain zero.')
