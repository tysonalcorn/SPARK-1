# SPDX-License-Identifier: MIT
from carrier import *
def fused():
    h=(home/'input'/'S46-full.zip').read_bytes()
    assert sha256(h).hexdigest()=='70772036e3aba338971540f8f2e038910d70fc0bcb636e705dd1d5c0b4af9fc8'
    d=models(h)
    c=read_gauge('conversion')
    removed={k:v for k,v in d.items() if k.startswith(('G28_S_','G28_R_cup','G28_R_ring')) or k=='G28_U_channel'}
    assert len(removed)==40
    keep={k:v for k,v in d.items()if k not in removed}
    body=keep|c
    dims0={k:dims(t)for k,t in body.items()}
    save('option',[dict(id=k,bounds=ext(t))for k,t in body.items()])
    cq.Compound.makeCompound(list(body.values())).exportBrep(str(out/'option.brep'))
    def near(v,b):
        return {k:t for k,t in v.items() if bb(dims0[k],b)}
    local=near(keep,(-185,-348,602,85,-200,998))
    rows=[]
    compare('shoulder',c,local,rows)
    w=read_gauge('gear')
    low=near(body,(-320,-360,0,360,360,345))
    compare('wheel',w,{k:t for k,t in low.items() if k not in w},rows)
    compare('tool',read_gauge('drivers')|gx('access'),{k:t for k,t in low.items()if k not in w},rows)
    bay={k:v for k,v in low.items()if not (k.startswith('W9_')and k.endswith(('crown','sweep')))}
    p=read_gauge('saddles');plates=read_gauge('fairing')
    compare('energy enclosure',plates|p,bay,rows,True)
    for s,L in [(1,'L'),(-1,'R')]:
        # Whole protected sled swept volume to Y+/-485. Excludes only removed doors/fairings.
        q=cub(-165,165,177,485,205,333)
        compare('draw',{'continuous_'+L:flip(q,s)},bay,rows)
    compare('service eyes',read_gauge('service'),{k:v for k,v in near(body,(-180,-180,914,180,180,982)).items() if not k.startswith(('Q0_','Q1_','Q2_','Q3_'))},rows)
    assembly('alternate_floor',bay|p|plates,False)
    save('synchronized',rows)
    print('reloaded',len(read_gauge('option')))
if __name__=='__main__':fused()
