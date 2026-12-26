# SPDX-License-Identifier: MIT
"""Service cheek and wrist standoff gauges. Small fasteners are geometry only."""
from dock import *
def parts():
    a=box(34,-285,-15,22,7.5,30).fuse(box(34,-286,-15,10,1,30)).clean()
    # One side cover with rounded margins and inset face, clear top and bottom ventilation.
    def rounded(s,r):
        return cq.Workplane('XY').newObject([s]).edges('|Y').fillet(r).val()
    panel=rounded(box(44.7,-289,-23,99,4,46),11)
    panel=panel.fuse(rounded(box(58,-285,-23,85,5.8,46),10)).clean()
    panel=panel.cut(rounded(box(61,-286,-20,79,9,40),8))
    # Slot and stripe are different colors on the same face. Filament transition optional.
    for x in (89,100,111):
        slot=rounded(box(x-2,-291,-10,4,9,20),1.8).rotate((x,0,0),(x,1,0),-25)
        panel=panel.cut(slot)
    r={}
    for n in [-1,1]:
        s=9*n
        # M2.5 x 8 grade and retention unselected
        panel=panel.cut(cy(50,-290,s,1.45,7)).cut(cy(50,-290,s,2.6,3.5))
        a=a.cut(cy(50,-286,s,1.25,7.5))
        bolt=cy(50,-289,s,2.25,2.5).fuse(cy(50,-286.5,s,1.25,8)).clean()
        r['cheek_M25_'+str(n)]=bolt
    r['adapter']=a
    r['cheek']=panel
    assert all(len(t.Solids())==1 and t.isValid() for t in r.values())
    return r
def run():
    c=parts()
    assembly('cheek',c)
    m={k:s.Volume()*(.00127 if k=='cheek'else .0027 if k=='adapter'else .00785)for k,s in c.items()}
    print(m,sum(m.values()))
    for k,s in c.items():
        for j,q in c.items():
            if j>k:assert intersect(s,q)<1e-5,(j,k)
    v=body44()
    fixed={k:t for k,t in v.items()if groups.get(k,-1)<0}
    fixed['top_handle']=carrier()
    static={k:dims(t)for k,t in fixed.items()}
    result=[]
    for label,a,gap in cases():
        if a is None or label.startswith(('tray','usb')):continue
        poseparts={k:transform(k,v[k],a)for k in ['G28_U_channel','G28_F_yoke','G28_E_gauge','G28_W_gauge','G28_P_output','G23_bridge','trim_forearm','V25_dist_shell','V25_prox_shell','cuff']}
        if label=='park':poseparts['body']=move(palm()['body'],0,W,-76)
        env=fixed|poseparts|gauge(label)
        for k,t in c.items():
            s=move(t,0,pivot(a)[2],a[2])
            sbox=dims(s)
            for j,r in env.items():
                if bb(sbox,static[j] if j in static else dims(r)):
                    result.append(dict(pose=label,key=k,target=j,volume=intersect(s,r)))
    for route in ['dock','revised']:
        rows=read((out/(route+'.csv')).read_bytes())
        for r in rows:
            if route=='revised'and not r['name'].startswith('tray'):continue
            if route=='dock':
                x=float(r['x']);z=float(r['z'])
                name='usb_'+r['pose']
                a=joints(x-13,z+30+float(r['lift']),-90,174)
                env={k:t for k,t in fixed.items() if k not in ('S25_sleeve','S25_dummy','top_handle')}
                env['handle']=carrier().translate((x-150,0,z-495))
                if x>400:env['mock_host']=box(464,-343,700,22,160,160)
            else:
                name=r['name']
                a=[float(r['a']),float(r['a'])+float(r['e']),-90]
                env=fixed|gauge(name.split('-')[0])
            s=move(c['cheek'],0,pivot(a)[2],a[2])
            bq=dims(s)
            for j,t in env.items():
                if bb(bq,static[j] if j in static else dims(t)):result.append(dict(pose=name,key='cheek',target=j,volume=intersect(t,s)))
    save('cheek_pairs',result)
    print('collisions',[x for x in result if x['volume']>1e-4])
if __name__=='__main__':run()
