# SPDX-License-Identifier: MIT
"""Update the R46 challenge with actual mass occurrence sums and stowed joint locations."""
from common import *
from itertools import product
def make(src,out):
    def M(k,file):return read(member(src,k,file))
    def s(path):return M("S42","studies/s42/results/"+path+".csv")
    ref=read(get(src,"parts.csv"))
    bodies={r['id']:list(map(float,r['bounds_mm'].split())) for r in ref}
    xyz=lambda r: list(map(float,r['bounds'].split()))
    density={r['id']:float(r['density_g_cm3'])for r in M("S42","studies/s39/results/parts.csv")if r['density_g_cm3']!='gauge'}
    retained={}
    for r in s("front")+s("back"):
        if r['group']=='bench envelope':continue
        k=r['id']
        if k in retained:assert retained[k]==r
        retained[k]=r
    assert len(retained)==280
    rows=[]
    def add(scope,item,m,zlo,zhi):
        rows.append(dict(group=scope,id=item,kg=m,lo=zlo,hi=zhi))
    for k,r in retained.items():
        if k.startswith('post')or '_218_'in k or k.endswith('_218'):continue
        add('skin-frame',k,float(r['mm3'])*density[k]/1e6,*([float(r['cz'])+(0 if '_855_' in k or k.endswith('_855') else 45)]*2))
    assert len(rows)==232
    for r in M('G42','studies/g42/results/adapter.csv'):
        tag='posts' if r['id'].startswith('post')and not r['id'].endswith('_end') else 'adapter'
        # use plate thickness mid-height, include screw weights in same equivalent proxy
        add(tag,r['id'],float(r['g'])/1000,xyz(r)[2],xyz(r)[5])
    for r in M('L20','all-mass.csv'):
        if not r['role'].startswith('bench'):add('neck',r['id'],float(r['g'])/1000,float(r['zmin']),float(r['zmax']))
    for r in M('S42','BOM.csv'):
        key=r['line_id']
        mass={'E-G-S':1.170,'E-G-E':.800,'E-G-W':.380}
        if key in mass:
            assert float(r['quantity'])==1
            k='G28_'+key[-1]+'_gauge';b=bodies[k]
            add('bare-drives',k,mass[key],b[2],b[5])
    assert len(rows)==974
    write(out,'contents',rows)
    groups=['adapter','posts','skin-frame','neck','bare-drives']
    def agg(g):
        t=[r for r in rows if r['group']==g]
        m=sum(r['kg']for r in t)
        coord=[sum(r['kg']*r[p]for r in t)/m for p in ['lo','hi']]
        return dict(group=g,count=len(t),kg=m,z0=coord[0],z1=coord[1])
    known={g:agg(g)for g in groups};write(out,'installed',known.values())
    basekg=sum(t['kg']for t in known.values())
    assert abs(basekg-17.951861)<2e-5
    amounts=[];tall=[]
    for base,body,rating,deck in [('MP400',70,100,411),('Apollo2',40,80,277),('Hermes48',60,50,357),('RB1',30,50,251),('SWD-proxy',40.20163475,110,135)]:
        for variant,m,h in [('none',0,0),('N40',11.1,144),('N50',13.8,145),('N60',16.6,148)]:
            # Stock extension to lower deck ONLY as a material allowance. No repeated stock rows.
            extra=4*(411-deck)*.0247*.45359237/25.4
            part=basekg+extra+m
            cap=min(110-body,rating)
            amounts.append(dict(base=base,pack=variant,kg_excluding_oem=part,post_growth_kg=extra,partial_total=part+body,upper_allowance=cap,residual=cap-part))
            if base!='Apollo2':continue
            for dz,zcol in product([0,40],['z0','z1']):
                j=40*100+extra*((411+deck)/2+13)
                for k,r in known.items():
                    j+=r['kg']*(r[zcol] if k!='adapter'else deck+dz+6.5)
                j+=m*(deck+dz+13+h/2)
                # Decreasing available stock length at a raised deck ignored, charge full stock proxy.
                z=j/(part+body);budget=(part+body)*300-j
                tall.append(dict(pack=variant,added_height=dz,neck_arm_post_bound=zcol,kg=part+body,cg=z,overturning_budget_kg_m=budget/1000,extra_at_800_mm=budget/500,extra_at_600_mm=budget/300,cg_if_extra5kg_800=(j+4000)/(part+body+5),oem_base_z_for_300_with_extra5=(300*(part+body+5)-j)/40))
    write(out,'budget',amounts);write(out,'installed_balance',tall)
    # Report existing exterior axis by actual XYZ. Plan only, includes obstructions, not qualified passage.
    box=[]
    for tag,items in [('S30',ref),('minus battery and carriers',[r for r in ref if r['module']not in('03-battery','02-carriers')])]:
        bounds=[(min if i<3 else max)(float(q['bounds_mm'].split()[i])for q in items)for i in range(6)]
        x,y,z,X,Y,Z=bounds
        for k,halfL,halfW in [('self',0,0),('Apollo2',261.5,261.5),('Hermes48',232.5,272.5)]:
            L=max(X,halfL)-min(x,-halfL);W=max(Y,halfW)-min(y,-halfW)
            for a in [0,2,5,10]:
                rad=math.radians(a)
                projection=W*math.cos(rad)+L*math.sin(rad)
                box.append(dict(source=tag,donor=k,yaw=a,x_base=x,X_base=X,y_base=y,Y_base=Y,crown_or_mast=Z,L=L,W=W,width_at_yaw=projection,side_margin_centered_815=(815-projection)/2))
    write(out,'dimensions',box)
if __name__=='__main__':make(*sys.argv[1:])
