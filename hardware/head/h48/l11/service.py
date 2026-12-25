"""Stage-for-stage review of the low front cassette in the complete parked assembly."""
from pods import *

def run(src,ref):
    p,b,f,s,new,frame=study(src,ref)
    p,b,d=merged(p,b)
    leaf={k for k in p if k=='T8_L1_leaf'or k.startswith('T9_L1_leaf_')}
    assert len(leaf)==9
    seen=[]
    changed=(new&p.keys())|set(d)
    nav=Scene({k:p[k]for k in sorted(changed)},b)
    def screen(c,stage,k,q):
        hits=c.check(q,{k})
        check=bb(q)
        above=[(round(b[n][2]-check[5],3),n)for n in changed if
               np.min(np.minimum(b[n][3:5],check[3:5])-np.maximum(b[n][:2],check[:2]))>0 and b[n][2]>=check[5]]
        gap,which=min(above,default=('',''))
        if stage=='draw bound':
            # AABB lower bounds then exact distances to the candidate set.
            ranks=[(200.,'capped')]
            for name in nav.candidates(q,200):ranks.append((q.distance(p[name]),name))
            dist,dname=min(ranks)
            hdist,hname=min(pair for pair in ranks if not pair[1].endswith('_panel'))
        else:dist=hdist=None;dname=hname=''
        seen.append(dict(stage=stage,id=k,conflicts=' '.join(sorted(hits)),count=len(hits),
                         mm3=round(sum(hits.values()),6),z_above=gap,nearest_above=which,
                         to_changes_capped_200=round(dist,4)if dist is not None else '',near_change=dname,hardware_capped_200=round(hdist,4)if hdist is not None else '',near_hardware=hname,release=0))
        if hits:print(stage,k,hits)
    comp=Scene(p,b)
    carrier={k:p[k]for k in s if s[k]=='swap'}
    for k,u in s.items():
        if u!='shop':screen(comp,'seated',k,p[k])
    cover={k:q for k,q in p.items()if k not in leaf}
    dock=Scene(cover,b)
    screen(dock,'service dock','slender landing',box(45,650,-44,44,228,249))
    service=cover|f
    staged=Scene(service,b)
    for k,q in f.items():screen(staged,'handoff',k,q)
    gates={'gate_L','gate_R','gatebolt_L','gatebolt_R','stop_front_1','stop_front_-1'}
    draw=Scene({k:v for k,v in cover.items()if k not in gates and k not in carrier}|{'support':f['support']},b)
    for k,q in (carrier|{k:v for k,v in f.items()if k!='support'}).items():
        x,y,z,X,Y,Z=bb(q)
        screen(draw,'draw bound',k,box(x,X+405,y,Y,z,Z))
    for y in [-60,60]:
        screen(staged,'gate bit','gatebolt_'+('L'if y>0 else'R'),cx(3,142.6,297.6,233.5,y))
        screen(draw,'gate removal',str(y),box(136,304,y-12,y+12,228,282))
    def drop(*names):return Scene({k:v for k,v in service.items()if k not in names},b)
    tools=drop('keeper','keeper_nut')
    for k,r,y,Y in [('stem',1.5,-90,12),('driver',3,-90,-4.5),('socket',4.25,4.5,90)]:
        screen(tools,'keeper tool',k,cy(r,y,Y,283,157))
    unplug=drop('face_1','face_-1')
    for y,w,t in [(45,17.55,7.95),(-45,10,5)]:
        for i,title in enumerate(['isolated housing straight','hypothetical boot plus 3']):
            screen(unplug,title,str(y),box(114,325,y-w-3*i,y+w+3*i,370-t-3*i,370+t+3*i))
    pin=drop('pin','keeper','keeper_nut')
    screen(pin,'pin entry','stem',cz(4,276,386,157,0))
    screen(pin,'pin entry','head',cz(7,320,390,157,0))
    key=lambda r:(r['stage'],r['id'])
    expected=rows(ref/'transfer.csv')
    assert len(seen)==len(expected)==93 and set(map(key,seen))==set(map(key,expected))
    print('Full transfer checks',len(seen),min((r['z_above'],r['id'])for r in seen if r['z_above']!=''))
    emit(Q/'combined.csv',seen)
    seen=[]
    for k in sorted(leaf):
        if k.endswith('_M3'):
            x,y,z,X,Y,Z=bb(p[k])
            screen(comp,'bit',k,cx(1.7,X,X+155,(z+Z)/2,(y+Y)/2))
            screen(dock,'retract',k,p[k].translate((7,0,0)))
        for dx in [0.1,2,4,6,8,20,30,42,51,60,80,140]:
            screen(dock,'closed group +'+str(dx),k,p[k].translate((dx,0,0)))
    emit(Q/'cover.csv',seen)
    print('Leaf checks',len(seen),min((r['z_above'],r['id'])for r in seen if r['z_above']!=''))
if __name__=='__main__':run(*map(Path,sys.argv[1:3]))
