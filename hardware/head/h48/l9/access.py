"""Compare actual parked L9 solids and service corridors. Dimensions in mm."""
from model import *
from itertools import product


def common(q,h):
    return sum(abs(t.Volume()) for t in q.intersect(h).Solids())


def run(src,dest):
    dest.mkdir(exist_ok=True,parents=True)
    keep,new=staged(src)
    parts=keep|new
    meta={r['id']:np.fromstring(r['bounds_mm'],sep=' ')for r in rows(HERE.parent/'l8/review/positions.csv')}
    bounds={k:meta[k]for k in keep}|{k:bb(q)for k,q in new.items()}
    keys=list(parts)
    coords=np.array([bounds[k]for k in keys])
    def near(q):
        b=bb(q)
        over=np.minimum(b[3:],coords[:,3:])-np.maximum(b[:3],coords[:,:3])
        return [keys[i]for i in np.where(over.min(axis=1)>=-.001)[0]]
    table=[]
    for k,q in new.items():
        for h in near(q):
            if h in new and k>=h: continue
            v=common(q,parts[h])
            table.append(dict(changed=k,other=h,common_mm3=round(v,8)))
            if v>1e-5: print('positive',k,h,v,flush=True)
    emit(dest/'joints.csv',table)
    print('static',len(table),'positive',sum(r['common_mm3']>1e-5 for r in table),flush=True)
    test=[]
    def assess(tag,g,skip=(),expected=()):
        hits={}
        inspected=0
        for h in near(g):
            if h in skip:continue
            inspected+=1
            v=common(g,parts[h])
            if v>1e-5:hits[h]=v
        ok=set(hits)==set(expected)
        test.append(dict(case=tag,candidates=inspected,found='|'.join(sorted(hits)),expected='|'.join(sorted(expected)),
                         max_mm3=round(max(hits.values(),default=0),7),match=int(ok)))
        if not ok:print('CHECK',tag,hits,flush=True)
    for s,t in product([-1,1],repeat=2):
        key=f'{s}_{t}'
        cover='N9_door_'+key
        receiver='N9_fixed_'+key
        movable=[k for k in new if k==cover or k.startswith(('N9_cap_'+key+'_','N9_rivet_'+key+'_'))]
        anchors=[k for k in new if k.startswith('N9_insert_'+key+'_')]
        assert len(movable)==7 and len(anchors)==2
        def gauge(name,q,skip=(),expected=()):
            assess(key+'_'+name,xyz(q,s,t),skip,expected)
        # Full travel past all other members. Parent flange, lips and screws checked separately.
        gauge('slide_240',box(26.7,350,119.7,158.1,893.9,973.3),movable+[receiver]+anchors)
        gauge('glove_outside',box(168,380,96,199,892,976))
        for z in (908,950):
            bolt='N9_cap_'+key+'_'+str(z)
            gauge('driver_'+str(z),cx(1.60,37.05,355,z))
            gauge('withdraw_cap_'+str(z),cx(2.75,34,47.5,z),[bolt])
            gauge('shank_'+str(z),cx(1.50,18,44.5,z),[bolt])
            gauge('rivet_blocks_'+str(z),cx(2.75,46.8,49.8,z),[bolt],
                  [k for k in movable if k.startswith('N9_rivet_'+key+'_'+str(z)+'_')])
        for dx in (.05,1.5,5,21,50,81):
            assess(key+'_lip_'+str(dx),parts[cover].translate((s*dx,0,0)),movable)
        y=138 if t>0 else 136
        main='N9_M8_'+key
        back='N9_M5_'+key
        shim='N9_shim_'+key
        # Axial approach from front or rear with adjacent guards and arm installed.
        gauge('handle_inner',box(34,390,y-13.4,y+32,891,963),movable)
        # Preserve the rejected wide inward swing as a negative control.
        wrong=[receiver]+([n for n in keep if n.startswith('G2_pin_'+key+'_')]if t<0 else [])
        gauge('wrong_swing',box(101,390,y-20,y+50,891,963),movable,wrong)
        gauge('outside',box(139,390,y-20,y+50,891,963),movable)
        for x,h,r,bolt,seat in [(62,889,3,main,884.6),(49,888,2.5,back,883)]:
            size=str(x)
            blocked=[cover]+([k for k in movable if k.startswith('N9_rivet')]if x==49 else [])
            gauge('closed_'+size,cz(r,h+.05,h+80.05,x,y),(),blocked)
            # 14 to 30 degrees outward from local X. Bound round wrench sections and
            # oriented grip strip including a straight approach along X from outside.
            sa,ca=np.sin(np.radians(14)),np.cos(np.radians(14))
            sb,cb=.50,np.cos(np.radians(30))
            for u,v in [(0,30),(30,50),(50,80),(80,120),(120,150)]:
                gauge('wrench_'+size+'_'+str(u),box(x+u*cb-13,390,y+u*sa-13,y+v*sb+13,891,938.5),movable)
            for u in range(70,130,10):
                gauge('grip_'+size+'_'+str(u),box(x+u*cb-28*sb,390,y+u*sa-28*ca,y+(u+10)*sb+28*ca,893,955),movable)
            gauge('open_'+size,cz(r,h+.05,h+80.05,x,y),movable)
            gauge('socket_'+size,cz(6.75,h+1.5,938.5,x,y),movable)
            gauge('screw_head_'+size,cz(7.0 if x==62 else 4.25,seat,h+26,x,y),movable+[bolt])
            gauge('thread_path_'+size,cz(4 if x==62 else 2.5,seat-(18 if x==62 else 16),seat+26,x,y),movable+[bolt])
            # Fixture requirements. M8 leaves before M5. Insert in reverse.
            omit=movable+[main,shim]+([back]if x==49 else [])
            gauge('transfer_'+size,box(x-8.5,355,y-8.5,y+8.5,900,938.5),omit)
            gauge('capture_'+size,cz(8.15 if x==62 else 7,883,921,x,y),omit)
        print('Checked',key,flush=True)
    emit(dest/'access.csv',test)
    print('access',len(test),'disagreements',sum(1-r['match']for r in test))
    assert all(r['common_mm3']<=1e-5 for r in table)
    assert all(r['match'] for r in test)


if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]))
