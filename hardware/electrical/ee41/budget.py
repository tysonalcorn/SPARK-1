"""Energy, voltage and heat budget for an unknown replacement base. No rated-pass inference."""
import csv,math,sys
from pathlib import Path
root=Path(sys.argv[1])
A=list(csv.DictReader((root/'events.csv').open()))
T=[]
for pack,wh in [('N40',1920),('N50',2400),('N60',2880)]:
    for scenario in ('combined','high'):
        for R in (.15,.35):
            s=[r for r in A if (r['pack'],r['profile'])==(pack,scenario)and float(r['seconds'])>0]
            t=sum(float(r['seconds'])/3600 for r in s if r['state']in ('lip','turn','roll'))
            aux=(71.131765+34+55)/.90+22 if scenario=='combined'else(132.722353+34+57.85)/.90+22
            assert all(abs(float(q['bus_W'])-aux-(37*float(q['reverse_allow_W'])-12))<.01 for q in s if q['state']in ('lip','turn','roll'))
            def chemical(p):
                assert 4*R*p<42*42
                return 84*p/(42+math.sqrt(42*42-4*R*p))
            fixed=sum(chemical(float(r['bus_W']))*float(r['seconds'])/3600 for r in s if r['state']not in ('lip','turn','roll'))
            # Convert remaining chemical watt-hours to a constant traction ceiling.
            # 37 V loss allocation reproduces the inherited reverse-block allowance.
            I=(wh*.6-fixed)/t/42
            pflat=(I*(42-I*R)-aux-12/37)/(1+1/37) if I>0 else ''
            pvolt=(41/R-aux-12/40)/(1+1/40)
            rest=min(42-chemical(float(r['bus_W']))/42*R for r in s if r['state']not in ('lip','turn','roll'))
            T.append([pack,scenario,R,t,fixed,aux,wh*.6-fixed-chemical(aux+12/37)*t,pflat,pvolt,rest,0])
with (root/'replacement.csv').open('w',newline='')as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('pack profile ohm moving_h fixed_Wh moving_aux_W margin_zero_traction_Wh average_ceiling_W floor_ceiling_W rest_min_V release'.split())
    for row in T:w.writerow([round(v,6) if type(v)==float else v for v in row])
