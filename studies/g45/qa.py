# SPDX-License-Identifier: MIT
from common import *
from hand import jaws
def witness():
    rows=data('overview')
    shape=cq.Shape.importBrep(str(out/'overview.brep'))
    print('inventory',len(rows),len(shape.Solids()))
    v=dict(zip([r['id']for r in rows],shape.Solids(),strict=True))
    assert len(v)==len(rows)
    for r in rows:
        assert all(abs(float(z)-b)<.005 for z,b in zip(r['bounds'].split(),dims(v[r['id']])))
    src,tray,u,usb=jaws()
    # Register changed G44 cuff, cheek and adapter on moving wrist as in the visual replay.
    upgrade({k:t for k,t in v.items()if k.startswith(('bezel_arm_','bezel_bar','trim_forearm'))})
    obstacles={k:t for k,t in v.items() if not (groups.get(k,-1)>=0 or k.startswith(('cuff','bezel_arm_','trim_forearm','G28_E_','cheek')) or k in ('body','hi','lo','G28_U_channel','G28_F_yoke','V25_dist_shell'))}
    bs={k:dims(t)for k,t in obstacles.items()}
    ledger=[];conflicts=[]
    def view(tag,obj,exclude,angles):
        hits=0;tested=0
        for k,s in obj.items():
            b=dims(s)
            for j,d in bs.items():
                if j in exclude or not bb(b,d):continue
                volume=intersect(s,obstacles[j])
                hits+=volume>1e-4;tested+=1
                conflicts.append(dict(pose=tag,part=k,object=j,mm3=volume,hit=int(volume>1e-4)))
        for j in ['adapter','cheek','G28_P_output','G23_bridge','G28_W_gauge','G28_F_yoke','G28_U_channel']:
            assert groups.get(j,-1)>=0,j
            t=transform(j,v[j],angles);d=dims(t)
            for k,s in obj.items():
                if not bb(d,dims(s)):continue
                volume=intersect(s,t)
                hits+=volume>1e-4;tested+=1
                conflicts.append(dict(pose=tag,part=k,object=j,mm3=volume,hit=int(volume>1e-4)))
        ledger.append(dict(pose=tag,bodies=len(obj),vs=len(obstacles)+7-len(exclude),tested=tested,hits=hits))
    points=[(265,523),(265,558),(265,608),(325,667),(385,737),(420,797),(475,843)]
    keyframes=[]
    for n,((x,z),(X,Z)) in enumerate(zip(points,points[1:])):
        for i in range(10):keyframes.append((x+(X-x)*i/10,z+(Z-z)*i/10))
    keyframes.append(points[-1])
    for n,(x,z) in enumerate(keyframes):
        a=joints(x,z,-90,174)
        assert a
        obj={k:t.translate((x-265,0,z-523))for k,t in (tray|{'ordinary':src['ordinary'],'body':src['body']}).items()}
        view('closed_'+str(n),obj,set(),a)
        if n in [0,60]:
            for delta in [0,1,3,5,8,12,16,22,32,42,52]:
                q={'ordinary':obj['ordinary'],'body':obj['body'].translate((0,0,delta))}
                for j,t in tray.items():q[j]=obj[j].translate((8 if j=='hi'else -8,0,delta))
                view('opening_'+str(n)+'_'+str(delta),q,set(),joints(x,z+delta,-90,174))
    for r in g('dock'):
        x,z,lift,gap=map(float,(r['x'],r['z'],r['lift'],r['gap']))
        q={j:t.translate((x-150,0,z-495))for j,t in u.items()if j in ['S25_sleeve','S25_dummy','T']}
        pos=(gap-30)/2
        for k,t in usb.items():q[k]=t.translate((x-150+(pos if k=='hi'else -pos),0,z-495+lift))
        view('holder_'+r['pose'],q,{'top_handle','S25_sleeve','S25_dummy'},joints(x-13,z+30+lift,-90,174))
    save('sweep',ledger);save('sweep_pairs',conflicts)
    print('flags',sum(r['hits']for r in ledger))
    # Compare keyed shoulder arrest at exterior face without altering existing construction.
    brake={}
    for name,R,h in [('size140',73.5,53.4),('size160',83,57.45)]:
        brake[name]=cyl(S,-311-h,R,h)
    case={k:t for k,t in v.items()if bb(dims(t),(-100,-383,840,80,-310,1020))}
    contacts=[]
    compare('direct-face',brake,case,contacts)
    save('brake_fit',contacts);assembly('brake_alternates',brake)
    for k in ['pod','holder_pair','tray_pair','brake_alternates']:
        q=cq.importers.importStep(str(out/(k+'.step'))).solids().vals()
        assert len(q)==len(data(k))
        assert all(t.isValid() for t in q)
        print('STEP',k,len(q),sum(t.Volume()for t in q)-sum(float(r['mm3'])for r in data(k)))
if __name__=='__main__':witness()
