# SPDX-License-Identifier: MIT
from carrier import *
def rounded(a,b,c,l,w,h,r):
    return cq.Workplane('XY',origin=(a,b,c)).box(l,w,h).edges().fillet(r).val()
def run():
    body=read_gauge('parked')
    loc={r['id']:tuple(map(float,r['bounds'].split()))for r in data('parked')}
    r={k:s for k,s in body.items() if bb(loc[k],(-245,-278,171,256,278,455)) or bb(loc[k],(-195,-160,59,195,160,166))}
    assembly('bay_zone',r,False)
    trade(r)
def trade(r):
    rows=[];plates={};p={}
    sel={k:v for k,v in r.items()if not(k.startswith('W9_')and k.endswith('crown'))}
    for s,L in [(1,'L'),(-1,'R')]:
        for sign,U in [(1,'f'),(-1,'a')]:
            x=sign*81
            p[L+U+'_1290']=box(x-76,s*217.5-33,209,152,66,101)
        shelf=cub(-165,165,177,258,205,208).fuse(cub(-165,165,177,180,208,310),cub(-165,165,255,258,208,310))
        for x in [-165,-1.5,162]:shelf=shelf.fuse(cub(x,x+3,180,255,208,312))
        # Terminal space shown as separate off-limits region. Direction and pigtails unknown.
        p[L+'_space']=flip(cub(-162,162,180,255,310,333).cut(cub(-1.5,1.5,179,256,309,313)),s)
        p[L+'_tray']=flip(shelf,s)
        # Width-bounded temporary fairing study. Opens downward, two printable reference sections.
        full=rounded(0,221.5,261,440,99,179,27).cut(rounded(0,221.5,261,434,93,173,24),cub(-240,240,160,275,140,199))
        for sg in [-1,1]:
            a,b=(.8,227)if sg>0 else(-227,-.8)
            plates[L+'_cover'+str(sg)]=flip(full.intersect(cub(a,b,164,276,191,354)),s)
    assembly('saddles',p)
    assembly('fairing',plates)
    compare('stock crown',p,r,rows,True)
    compare('saddles',p,sel,rows,True)
    compare('fairing',plates,sel|p,rows,True)
    routes=[]
    for s,L in [(1,'L'),(-1,'R')]:
        for step in [0,25,75,140,210,260]:
            hits=compare('slide %s %d'%(L,step),{k:v.translate((0,s*step,0))for k,v in p.items() if k.startswith(L)},sel,rows)
            routes.append(dict(L=L,step=step,n=len(hits)))
    save('egress',routes)
    # Alternate narrow single BLF-4810A. 320.04 x119.38 x78.74 nominal minus no margins.
    q={'BLF_left':box(-160.02,157.81,220.63,320.04,119.38,78.74),'BLF_center':box(-160.02,-59.69,72.63,320.04,119.38,78.74)}
    compare('different battery',q,sel,rows)
    assembly('excluded',q,False)
    save('bay_fit',rows)
if __name__=='__main__':trade(read_gauge('bay_zone')) if (out/'bay_zone.brep').exists() else run()
