"""SPARK-1 MIT • source, branch and fixed pack sensitivities. Offline arithmetic only."""
import argparse
import csv
import math
from pathlib import Path


def solve(e,r,p,d):
    """Upper watts P on common bus, drive watts D after 100 mOhm branch."""
    v=e
    for _ in range(160):
        if v<=0 or v*v < .4*d:
            raise ArithmeticError("No positive high-voltage solution")
        ib=2*d/(v+math.sqrt(v*v-.4*d))
        i=p/v+ib
        next_v=e-r*i
        if abs(next_v-v)<1e-10:
            assert abs(e*i-p-d-i*i*r-ib*ib*.1)<1e-6
            return i,ib,v,v-.1*ib,e*i
        v=next_v
    raise ArithmeticError("No convergence")


def table(out,name,cols,rows):
    with (out/name).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(cols.split())
        for row in rows:
            w.writerow([round(v,6) if isinstance(v,float) else v for v in row])


def run(out):
    # Source resistance includes the common pair, shunt, cell pack and connections.
    inputs=[(29.4,.085),(29.2,.085),(25.6,.125),(25.6,.205),(24,.205),(22.4,.205)]
    pilot=3.5*(1/.87-2.88/75)
    cases=[
        ('overlap',183.517973,170.45454545),
        ('logic_only',46,0),
        ('parked_enable',46,170.45454545),
        ('parked_bound',46,171),
        ('parked_plus_head',46+33.21391456,171),
        ('handover',46,85),
        ('survey',110.78333817+pilot,85),
        ('survey_bound',116,85),
        ('survey_stall',116,171),
        ('arm_proxy',230+pilot,0),
        ('arm_and_drive',230+pilot,85),
        ('head_and_drive',183.517973,85)]
    records=[]
    for e,r in inputs:
        for mode,p,d in cases:
            i,b,v,t,w=solve(e,r,p,d)
            # A static voltage/current screen does not decide whether a mode is permitted.
            margin=12-i
            steady=i<=10 and v>=23 and (not d or t>=22)
            records.append((mode,e,r,p,d,i,b,v,t,w,r*i*i,.1*b*b,margin,int(steady),0))
    table(out,'source.csv','case E_V R_ohm upper_W drive_W pack_A drive_A bus_V drive_V source_W common_loss_W branch_loss_W margin_to_12A static_10A_23V_22V release',records)
    assert all(row[5]>12 for row in records if row[0]=='overlap')
    assert all(row[-2] for row in records if row[1]>=25.6 and row[0] in
               {'logic_only','parked_enable','parked_bound','handover','survey','survey_bound'})
    assert not any(row[-2] for row in records if row[0]=='parked_bound' and row[1]<=24)
    duty=[(.5,110.78333817,85),(.2,230,0),(.15,82.466,0),(.15,57.1208096,0)]
    energy=[]
    for mode,e,r,extra in [('Pi',25.6,.125,0),('extra5',25.6,.125,5),
                           ('extra10',25.6,.125,10),('high_R',25.6,.205,0),
                           ('low_OCV',24,.205,0),('low_corner',22.4,.205,0),
                           ('gross40',25.6,.125,40/.88),('gross130',25.6,.125,130/.88)]:
        q=[solve(e,r,p+pilot+extra,d) for _,p,d in duty]
        w=sum(weight*values[-1] for (weight,_,_),values in zip(duty,q))
        energy.append((mode,e,r,extra,*[k[-1] for k in q],w,432/w,540/w,612/w,
                       540/q[0][-1],4*w,max(k[0] for k in q),min(k[2] for k in q),0))
    table(out,'energy.csv','case E_V R_ohm extra_W survey_W arm_W desk_W awake_W mixed_W h60 h75 h85 survey_h75 Wh_for_3h75 max_pack_A min_bus_V release',energy)
    assert abs(energy[0][8]-176.136094)<1e-5
    assert energy[1][10]<3<energy[0][10]
    # Analytic capacitor envelope. No resistor, board, switch or ramp is specified.
    caps=[]
    for c_mf in (.8,1.2,4.7,10,22):
        for e in (25.6,29.4):
            for ramp_ms in (20,100,350):
                c=c_mf*.001
                ia=c*e*1000/ramp_ms
                # Upper supply worst-current bound at 23 V, all converters downstream off.
                caps.append((c_mf,e,ramp_ms,ia,ia+46/23,.5*c*e*e,1000*c*e/2,
                             int(ia<=2),0))
    table(out,'capacitors.csv','load_mF V target_ramp_ms ideal_charge_A total_bound_A stored_J min_ms_at_2A fits_2A release',caps)
    print('Static rows',len(records),'energy cases',len(energy),'ramp bounds',len(caps))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    cli=argparse.ArgumentParser()
    cli.add_argument('output',type=Path)
    args=cli.parse_args()
    if args.output.resolve().is_relative_to(Path(__file__).resolve().parents[3]):
        raise ValueError('Use a fresh output directory outside the worktree')
    args.output.mkdir(parents=True,exist_ok=False)
    run(args.output)
