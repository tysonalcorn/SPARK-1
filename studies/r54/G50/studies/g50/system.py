# SPDX-License-Identifier: MIT
from core import *
def back(new):
    # y203 replaces y205 on right foot. Move hole AND countersink in pan.
    sh=new['D_sled']
    cell=cub(184.5,192,201.5,208.5,211,214)
    blank=cub(184.5,192,199.5,208.5,211,214)
    hole=cell.cut(sh)
    assert abs((cell.Volume()-sh.intersect(cell).Volume())-hole.Volume())<1e-3 and len(hole.Solids())==1
    print("void",ext(hole))
    pan=sh.fuse(hole).clean().cut(hole.translate((0,-2,0))).clean()
    t=new['D_back'].fuse(zc(188,205,214,1.5,9)).clean()
    t=t.cut(cub(158.05,198,197,245,228,305.8),cub(161.05,194,205.5,211,213,226),zc(188,203,214,1.5,9)).clean()
    return {'D_sled':pan,'D_back':t,'foot188':new['foot188'].translate((0,-2,0))}
def build():
    v=prior("overlay")
    rm=({r['id']for r in read(package('EE50-review').read('hardware/electrical/ee50/tables/interface.csv'))}-{'U_pan'})|{'U_sled'}
    assert rm<=v.keys()
    new=read_gauge('ee_installed')
    new.update(U_pan=v['U_sled'],D_sled=v['D_sled'])
    old_d={k:new[k]for k in ['D_sled','D_back','foot188']}
    revised=back(new)
    assembly('relief',revised)
    save('relief_mass',[dict(id=k,old_volume=t.Volume(),new_volume=revised[k].Volume(),delta_mm3=revised[k].Volume()-t.Volume())for k,t in old_d.items()])
    new.update(revised)
    cells=read_gauge('ee_bay_shared')
    op={'D_DC24','D_AM','D_DC24ends','D_AMends'}
    assert op<=v.keys()
    v={k:t for k,t in v.items() if k not in rm|op and not k.startswith(('LA_','RA_'))}
    new.update(read_gauge('passive'))
    assert not (set(v)&set(new))
    cols=[]
    compare("EE51_and_passive",new,v,cols,True)
    v.update(new)
    for name in ('split','shared'):compare('ee_'+name,read_gauge('ee_bay_'+name),v,cols,True)
    save('integrated',cols)
    v.update(cells)
    export('vehicle',v)
if __name__=="__main__":build()
