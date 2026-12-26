# SPDX-License-Identifier: MIT
from core import *
def run():
    vehicle=read_gauge('vehicle')
    v0=read_gauge("ee_installed")
    parts={k:v for k,v in vehicle.items() if not k[2:].startswith(('aft_lid','fore_lid','M4shell'))and bb([120,160,200,280,458,400],dims(v))}
    doors=read_gauge("ee_protected")
    load={k:v for k,v in parts.items()if k.startswith(('D_load','D_feed'))}
    fixed={k:v for k,v in parts.items()if k not in load and not k.startswith(('D_fork','D_lock'))}
    locks={k:v for k,v in parts.items()if k.startswith('D_lock')}
    gate={'D_fork':parts['D_fork']};cover={'D_guard':doors['D_guard']};tip={'D_source_tip':doors['D_source_tip']}
    rows=[];log=[]
    def screen(kind,mov,rest,x=0,y=0,z=0):
        n=len(rows);a={k:t.translate((x,y,z))for k,t in mov.items()}
        hits=compare(kind,a,rest,rows)
        log.append(dict(task=kind,dx=x,dy=y,dz=z,pairs=len(rows)-n,hit=len(hits),names=' '.join(hits)))
    screen('cap',cover|tip|locks,fixed)
    for u in (0,1,3,8,16,24,36,55,75,132):
        screen('release fork',gate,fixed|load,0,u)
        screen('engage shield',cover,fixed|tip,0,u)
        screen('depart',load,fixed|tip,0,u,-24)
    for m in [0,1]:
        scene=fixed if m else fixed|{'D_back':v0['D_back'],'foot188':v0['foot188']}
        for u in [0,8,16,20,24,26,28]:
            group=dict(load)
            if u>=16:group['moving_nose']=cub(161.05,176.95,201.75,238.25,305.65,313)
            for dx,dy in product([-2,0,2],repeat=2):
                screen(['EE51 input','G50 relief'][m],group,scene|(tip if u>=16 else {}),dx,dy,-u)
    save('wire_fit',rows);save('wire',log)
if __name__=='__main__':run()
