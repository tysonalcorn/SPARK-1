# SPDX-License-Identifier: MIT
"""Controlling S44 + L22 model. Arm group exchanged once, measured spatial bounds pending."""
from crown import *
import numpy as np
def run():
    z=archive(content('L22'))
    mod={(row['group'],row['scenario']):row for row in read(z.read('s44-module.csv'))}
    src=read(z.read('s44-delta.csv'))
    crown=read(z.read('centres.csv'))
    assert len(crown)==710
    H=sum(float(r['g'])for r in crown)/1000
    assert abs(H-4.751543942)<1e-5
    pose=read((out/'pose_change.csv').read_bytes())
    A=read((out/'final_tasks.csv').read_bytes())
    xyz=lambda r:np.array([float(r[k+'_mm'])for k in 'xyz'])
    test=[]
    for r in src:
        if r['additional_kg']!='0.5' or r['extended']!='1' or r['growth']!='1' or r['pack']not in ['B60','N40']:continue
        scenario=r['scenario']
        old=mod['arm_extended',scenario]
        est='adverse' if scenario=='high'else 'planning'
        new=next(x for x in A if x['estimate']==est)
        moving=float(new['moving'])
        fixed=float(new['arm_total'])-moving
        # S44 already carries separate arrest and loom growth. Allocate part to arm mass, debit at their old station.
        arrest=.27 if est=='adverse'else .18
        loom=.345 if est=='adverse'else .23
        # Remove old arm, extended dummy and placeholders once. L22 allowance included in input.
        M=float(r['total_kg'])-float(old['kg'])-.5-arrest-loom
        J=xyz(r)*float(r['total_kg'])-xyz(old)*float(old['kg'])-np.array([722.4,-265,930])*.5-np.array([-12.6,-265,900])*arrest-np.array([0,0,540])*loom
        for p in [x for x in pose if x['estimate']==est and x['name']in ('park','button1371.6','pull_down0.0','tray6','dock1012')]:
            # Same 500g challenge at shoulder for comparison and a separate task-specific mass case
            for mode in ['common','task']:
                w={'button1371.6':0,'park':.5,'pull_down0.0':0,'tray6':.5,'dock1012':.085}[p['name']]if mode=='task' else .5
                tool=([475,-263,836]if p['name']=='tray6'else [470,-263,780]if p['name']=='dock1012' else [-12.6,-265,930]) if mode=='task' else [-12.6,-265,930]
                arm=np.array([float(p['point_x_mm']),-265,float(p['point_z_mm'])])*moving+np.array([-12.6,-265,930])*fixed
                Mt=M+w+moving+fixed
                Jt=J+arm+np.array(tool)*w
                for wheels,bay in [(0,0)]+list(product([3,5,7],[12,20,28])):
                    # Carrier mass is already excluded in the L22 challenge. No second retirement.
                    if wheels:
                        new_mass=Mt-60+4*wheels+bay+5.3
                        new_moment=Jt-np.array([0,0,103])*60+np.array([-8,0,67.5])*wheels*4+np.array([0,0,205])*bay+np.array([26,0,85.5])*5.3
                    else:new_mass=Mt;new_moment=Jt
                    x,y,h=new_moment/new_mass
                    test.append(dict(pack=r['pack'],berth=r['space'],level=scenario,arm=est,pose=p['name'],load=mode,object_kg=w,
                        model='4WD'if wheels else 'Hermes',wheel=wheels,bay=bay,mass=new_mass,X=x,Y=y,Z=h,clearance_if_on_365=float(r['pack_z'])-365-(75 if r['pack']=='B60'else 72),
                        excess110=new_mass-110,excess_J300=(h-300)*new_mass*.001,uncertainty_neck_kg=.5,
                        moment50_arm22=1.5*((Mt-60)*9.80665*.05+.651*22.2)))
    save('integrated_mass',test)
    for p in test:
        if p['load']=='common'and p['pose']=='button1371.6' and (p['wheel'],p['bay']) in [(0,0),(5,20)] and p['berth']=='fixed_centre':
            print(p['pack'],p['model'],p['level'],*[round(p[k],2) for k in ['mass','X','Y','Z','moment50_arm22']])
    direct=[p for p in test if p['model']=='4WD'and p['berth']=='fixed_centre']
    print(len(direct),[(k,min(p[k]for p in direct),max(p[k]for p in direct))for k in ['mass','X','Y','Z']])
    print('out of mass, x, y, z',sum(p['mass']>110 for p in direct),sum(abs(p['X']+8)>50 for p in direct),sum(abs(p['Y'])>50 for p in direct),sum(p['Z']>460 for p in direct))
if __name__=='__main__':run()
