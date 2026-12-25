"""Reconcile only parked interfaces. Nominal geometry and exploratory material sensitivities."""
from pathlib import Path
from math import cos,sin,radians,pi
import csv
from collections import Counter
D=Path(__file__).resolve().parent
R=D/'results'
def rows(f):
    with f.open()as stream:return list(csv.DictReader(stream))
def write(f,rr):
    with f.open('w')as fp:
        w=csv.DictWriter(fp,list(rr[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rr)
def structure():
    stages=[]
    records={}
    for f in [D.parent/'l8/native/members.csv',D.parent/'l9/cad/register.csv',D.parent/'l10/neck/register.csv',R/'stays.csv']:
        for v in rows(f):
            for k in (v.get('drop')or v.get('replaces')or '').split('|'):records.pop(k,None)
            records[v['id']]=float(v.get('gram')or v.get('g'))
        stages.append(dict(stage=f.parent.parent.name,parts=len(records),total_g=round(sum(records.values()),6),
                           rails_g=round(sum(v for k,v in records.items()if k.startswith('K10_rail')),5)))
    write(R/'mass.csv',stages)
    assert len(records)==823
    beams=[]
    for d in rows(D.parent/'l9/restraint/stay-loss.csv'):
        N=max(float(d[k])for k in ('max_tension_N','max_compression_N'))
        S=float(d['shear_N'])
        for width in [12.7,12.4]:
            L=97.7
            E=68300
            net=width-3
            A=net*width
            I=min(width*net**3/12,width**4/12-pi*5**4/64-pi*2.5**2*.6**2)
            M=6*N
            drift=(S*L**3/3+M*L**2/2)/(E*I)
            nominal=N/A+(S*L+M)*.5*width*2**.5/I
            beams.append(dict(case=d['case'],lost=d['lost_xy'],width=width,axial_N=N,shear_N=S,
                 strip_mm4=round(I,4),old_drift_mm=d['cantilever_drift_mm'],trial_drift_mm=round(drift,6),stress_MPa=round(nominal,5)))
    write(R/'beam.csv',beams)
    for name in sorted(set(v['case']for v in beams)):
        print(name,max(v['trial_drift_mm']for v in beams if v['case']==name),max(v['stress_MPa']for v in beams if v['case']==name))
    # Corner sensor beam, force at inboard end. Wire slots modeled as strips of reduced section.
    supports=[]
    for h in [20,25]:
        for inertia in [1000,1500]:
            for load in [.5,2.,5.]:
                L=154
                theta=radians(40)
                def compliance(slot):
                    gap=18 if slot else 0
                    return sin(theta)**2/(8*(h**3-gap**3)/12)+cos(theta)**2/((h-gap)*8**3/12)
                # root at |Y|241. x from free end along strip. Count only the clipped part of each cut.
                baseline=compliance(False)*L**3
                extra=0
                for station in (96,133,170,207,244):
                    for sign in [-1,1]:
                        a,b=sorted([station-87-sign*7.4,station-87-sign*3.77])
                        a,b=min(L,max(a,0)),min(L,max(b,0))
                        extra+=max(0,b**3-a**3)
                # Each manufactured member has only one handed cut at each location.
                rigid=load*baseline/3/inertia
                trial=load*(baseline+extra*(compliance(True)-compliance(False)))/3/inertia
                supports.append(dict(height=h,E_MPa=inertia,tip_N=load,no_slots=round(rigid,5),both_hand_slots=round(trial,5)))
    write(R/'bracket.csv',supports)

def book():
    delta=[]
    pri={r['line_id']:r for r in rows(D.parent/'l11/delta.csv')}
    regs=rows(R/'register.csv')
    assert Counter(r['group']for r in regs)==Counter({'M2':54,'3415':14,'3692':40,'support':9,'edit':7,'M3a':10,'M3b':8,'M3c':8})
    for k,qty,n,desc in [
       ('SENS-07',20,40,'Replace L11 8 with 20 in total. Five per corner. Retire E-DOWN if this branch is selected. No protective rating.'),
       ('L11-03',54,54,'Replace 30 with 54. Two per carrier. Pool 9 existing 6363 separately. Check material and fastening.'),
       ('L11-07',9,9,'Replace the support set. Keep four side pads, change one front bar and four floor mounts. No manufacturing allowance.'),
       ('L11-08',1,0,'Specify protected channels, controllers, reset, sync, leads and disconnects. Retire overlapping electronics allocations only by review.')]:
        row=pri[k].copy()
        row.update(quantity=qty,cad_records=n,basis_or_open_issue=desc,price_action='replace_candidate',
                cost_reason='Total replacement of L11 study line. Do not add as another purchase.',reference_date='2026-12-25')
        if k=='L11-08':row.update(part_reference='Four isolated segments plus 27 drops',evidence='hardware/head/h48/l12/optics.md')
        if k=='L11-07':row.update(evidence='hardware/head/h48/l12/results/register.csv')
        if k=='SENS-07':row.update(related_lines='E-DOWN')
        if k=='L11-03':row.update(related_lines='S30-B177|S30-B201|S30-B207')
        if row['unit_price']!='TBD':row.update(extended_price='%.2f'%(qty*float(row['unit_price'])),order_count=qty)
        delta.append(row)
    write(D/'survey-delta.csv',delta)
    prior=round(sum(float(r['extended_price'])for r in pri.values()if r['extended_price']!='TBD'),2)
    nxt=pri|{d['line_id']:d for d in delta}
    new=round(sum(float(r['extended_price'])for r in nxt.values()if r['extended_price']!='TBD'),2)
    assert prior==255.05 and new==411.41
    print('pricing',prior,new)
    grp=[]
    for x,y,z in [('l11',8,7),('l12',20,7)]:
        details=rows(D.parent/x/'results/register.csv')
        typ=y*25+z*20;peak=(y+z)*40
        grp.append(dict(stage=x,carrier_count=y+z,mounts_g=round(sum(float(r['delta_g'])for r in details if r['group']=='support'),5),
            change_g=round(sum(float(r['delta_g']or 0)for r in details)+(y+z)*.5,5),typ_mA=typ,peak_mA=peak,
            typ_W=round(typ*.0033,4),peak_W=round(peak*.0033,4),rail_typ_3h_Wh=round(typ*.0033*3/.85,4),
            rail_peak_W=round(peak*.0033/.85,4)))
    write(R/'added.csv',grp)
    print(grp)
if __name__=='__main__':
    structure()
    book()
