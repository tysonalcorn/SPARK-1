# SPDX-License-Identifier: MIT
"""Shift transverse M4 blind taps clear of gate and cover-bar thread paths.
Apply after view.py to preserve the interference witness and clearance delta.
"""
from saddle import *
def apply():
    ref=read_gauge('lower')|read_gauge('draw_lugs')
    rep={};rows=[];moves=[];drill=[];keys={}
    for sg,p in [(1,'D'),(-1,'U')]:
        reflect=lambda u:flip(u,sg)
        bed=reflect(ref[p+'0bed']);deck=reflect(ref[p+'0deck'])
        for j,x in enumerate([-188.5,251.5]):
            label=p+'0post'+str(j)
            a=reflect(ref[label])
            # Restore stock locally. Re-bore front taps, then relocate vertical holes.
            a=a.fuse(cub(x-3,x+3,322,328,211,221),cub(x-3,x+3,322,328,307,317)).clean()
            a=a.cut(cy(x,321,217,2.5,17),cy(x,326,312,2,12),zc(x,309,209,2,11),zc(x,309,308,2,10)).clean()
            rep[label]=reflect(a)
            bed=clear(bed.fuse(cub(x-5,x+5,320,330,208,211)).clean(),x,309,208,False)
            deck=clear(deck.fuse(cub(x-5,x+5,320,330,317,320)).clean(),x,309,320)
            for y in [325,309]:
                for name,vert,hor,H in [('low',zc(x,y,211,2,9),cy(x,321,217,2.5,16),321),('high',zc(x,y,308,2,9),cy(x,326,312,2,11),326)]:
                    drill.append(dict(rail=label,y=y,part=name,thread_overlap=intersect(vert,hor),wall=H-(y+2)))
            for s in ['up','down']:
                oldid=label+'_325'+s
                newid=label+'_309'+s
                rep[newid]=ref[oldid].translate((0,-16*sg,0))
                moves.append(dict(old=oldid,new=newid,shift=-16*sg))
                keys[newid+'_key']=reflect(zc(x,309,120 if s=='up' else 320,2.5,88 if s=='up' else 119))
        rep[p+'0bed']=reflect(bed);rep[p+'0deck']=reflect(deck)
    rm={m['old'] for m in moves}
    near={k:t for k,t in ref.items() if k not in rm and k not in rep and dims(t)[2]<323}
    compare('revised',rep,near,rows,True)
    bench={k:t for k,t in (read_gauge('box')|rep).items()if k not in rm and any(j in k for j in ('wing','bed','post','deck','_rail'))}
    compare('new early',keys,bench,rows)
    save('threads',drill)
    save('revised_fit',rows);save('replace',moves)
    assembly('guide',rep)
    kg=[]
    for key,b in rep.items():
        oldid=key.replace('_309','_325')
        for t,sign in [(b,1),(ref[oldid],-1)]:
            c=t.Center()
            kg.append(dict(id=key,kg=sign*t.Volume()*(7.85e-6 if '_309'in key else 2.7e-6),x=c.x,y=c.y,z=c.z))
    save('guide_delta',kg)
    print('change',sum(t['kg']for t in kg))
    whole=read_gauge('parked')
    for k in rm:whole.pop(k)
    export('review',whole|rep)
if __name__=='__main__':apply()
