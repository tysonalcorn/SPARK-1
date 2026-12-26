# SPDX-License-Identifier: MIT
"""R46 and L21 comparison on model-specific H5M11-R148V reference points."""
from common import *
from itertools import product
EXTRA={
 'SPARK-1-R46-trade.zip':'86865a1c56de8f96034d85bc94e3365fac0d0888d62898b3a07dd224ae390d05',
 'SPARK-1-L21-review.zip':'de12d34503d707fd67f1c2b77ffb9f5451e877656cee6fb5276d8765be5d2e86'
}
def data(src,archive,filename):
    b=(Path(src)/archive).read_bytes()
    assert sha256(b).hexdigest()==EXTRA[archive]
    with zipfile.ZipFile(io.BytesIO(b)) as z:return read(z.read(filename+'.csv'))
def run(src,out):
    write(out,'additional',[dict(file=k,sha256=v)for k,v in EXTRA.items()])
    a,b=EXTRA
    first=data(src,a,'redesign')
    bounds={r['group']:r for r in data(src,a,'ledger')}
    second=data(src,b,'mass')
    assert len(first)==28 and len(second)==715
    six=.02277121;lead=.063
    neck=sum(float(r['g'])for r in second)/1000+six+lead
    n_mom=[sum(float(r['g'])*(float(r['bounds'].split()[i])-300)/1e6 for r in second)+.57425*six+.65*lead for i in [2,5]]
    dry=float(bounds['dry']['kg'])-float(bounds['head']['kg'])+neck
    m0=[float(bounds['dry'][k])-float(bounds['head'][k])+n_mom[i]for i,k in enumerate(['moment_low_kgm_about_300mm','moment_high_kgm_about_300mm'])]
    prior=data(src,b,'hermes')
    print('L21 incl screws and lead',neck,'moments',n_mom,'dry',dry,m0)
    packs={'N40':(11.1,144),'N50':(13.8,145),'N60':(16.6,148),'B60':(12.5,150)}
    records=[];actions=[]
    def calc(head,kg,pk,z,other,cut,lo,hi):
        mp,h=packs[pk]
        for obj,ctrl in product((0,.5),(0,1,2)):
            M=kg+obj+ctrl
            J0=lo+.63*obj+.2*ctrl
            J1=hi+.63*obj+.2*ctrl
            deficit=J1-60*(.300-.103)
            zmax=z-1000*deficit/mp
            zg=300+1000*deficit/M
            if pk=='N60' and z==636.5 or pk=='B60' and z==630:huse=313 if pk=='N60' else 300
            else:huse=h
            rec=dict(head=head,pack=pk,z_mm=z,pack_bottom_mm=z-huse/2,unallocated_kg=other,
                cut_at_940_kg=cut,carried_kg=obj,additional_control_kg=ctrl,total_kg=M,upper_kg=M-60,
                payload_balance_kg=110-M,low_kgm=J0,high_kgm=J1,max_base_z=300-J1*1000/60,
                z_low=300+1000*(J0-11.82)/M,z_high=zg,high_deficit_kgm=deficit,
                extra_cut_at_940_kg=max(0,deficit/.64),max_other_z_mm=450-deficit*1000/other,
                highest_pack_center_mm=zmax,highest_bottom_mm=zmax-huse/2,
                mass_and_high_cg_only=int(M<=110 and deficit<=0))
            records.append(rec)
            if obj==.5 and other==10 and z==460 and ctrl==0 and (cut>0 or head=='L21'):
                print(head,pk,'total/zlow/zhigh/deficit/morecut/maxother/maxbase/maxbottom',*[round(v,4) for v in [M,rec['z_low'],zg,deficit,rec['extra_cut_at_940_kg'],rec['max_other_z_mm'],rec['max_base_z'],rec['highest_bottom_mm']]])
            if head=='L21' and pk!='B60' and ctrl==0:
                old=next(r for r in prior if r['pack']==pk and float(r['bay_z'])==z and float(r['load'])==obj and float(r['open_kg'])==other and float(r['baseZ'])==100)
                assert abs(float(old['gross'])-M)<.00001 and abs(float(old['required_baseZ_max'])-rec['max_base_z'])<.0001
            if head!='L21' or z!=460 or obj!=.5:continue
            # Equivalent load at a horizontal datum, collinear adverse bending in one vertical plane.
            for plane,scenario in product((357,365),['park','travel','lever','high']):
                force,contactz,acc={'park':(0,0,0),'travel':(0,0,.30),'lever':(22.2,.93,0),'high':(5,1.3716,0)}[scenario]
                upper=M-60; w=upper*9.80665
                eccentric=w*.05
                inertia=(J1-(plane*.001-.3)*upper)*acc
                applied=force*(contactz-plane*.001)
                actions.append(dict(pack=pk,open_kg=other,ctrl_kg=ctrl,interface_mm=plane,scenario=scenario,
                    downward_N=w,assumed_upper_x_mm=50,external_force_N=force,force_height_m=contactz,acc_m_s2=acc,
                    gravity_moment_Nm=eccentric,external_moment_Nm=applied,inertia_moment_Nm=inertia,
                    bending_1p5_Nm=1.5*(eccentric+applied+inertia),lateral_1p5_N=1.5*(acc*upper+force),
                    downward_1p5_N=1.5*w,yaw_1p5_Nm=1.5*force*.31))
    for r in first:
        kg,z,other,cut,lo,hi=[float(r[key])for key in ('gross_kg','z_mm','assumed_other_kg','kg_removed_at_940','low_kgm','high_kgm')]
        calc('R46',kg,r['pack'],z,other,cut,lo,hi)
    for pk,(mp,h) in packs.items():
        for z,other in product({'N40':[460],'N50':[460],'N60':[460,554],'B60':[460,555,630]}[pk],[10,15]):
            calc('L21',60+dry+other+mp,pk,z,other,0,*[u+.15*other+(z-300)*mp/1000 for u in m0])
    write(out,'hermes',records);write(out,'mount',actions)
if __name__=='__main__':run(*sys.argv[1:])

