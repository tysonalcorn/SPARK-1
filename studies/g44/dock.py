# SPDX-License-Identifier: MIT
"""Conditional integration on the S44 archived body. Geometry only."""
from limits import *
from pod import reserve,bay
PINS['S44-body.zip']='d605c688f798885f7cbbaaba46711ce59bc67aee5a3da7c1aa0af92f0bdbe5b3'
def body44():
    z=archive(get(src,'S44-body.zip'))
    orig=z.read('order.txt').decode().splitlines()
    v={k.split('-',1)[1] if k.split('-',1)[0].isdigit() else k:q for k,q in zip(orig,cq.Shape.importBrep(io.BytesIO(z.read('assembly.brep'))).Solids(),strict=True)}
    assert len(v)==len(orig)
    for k in v:
        if k.startswith(('bezel_arm_','bezel_bar','trim_forearm')):groups[k]=1
    updated(v)
    return v
def carrier():
    foot=box(136,-269,502.5,12,12,12.5)
    handle=box(124,-275,515,26,24,20)
    # Positive dual shoulder seats each enter a 26 mm gap and leave through a 36 mm gap
    return foot.fuse(handle,box(123,-278,511,28,30,4),box(123,-278,535,28,30,4)).clean()
def revised_palm(opening,mode):
    hand=palm(opening)|{'adapter':bracket()}
    if mode=='usb':
        # Full width thin contact pad at X=165..183, 2 mm additional inward protrusion each side.
        for key,sg in [('lo',-1),('hi',1)]:
            pad=box(165,-276,opening/2-2 if sg>0 else -opening/2,18,26,2)
            # continuous backing across cable slot on this dedicated insert
            hand[key]=hand[key].fuse(pad,box(164,-268.5,opening/2 if sg>0 else -opening/2-8,19,11,8)).clean()
    return hand

def run():
    v=body44()
    held={k:v[k] for k in ['S25_sleeve','S25_dummy']}|{'T':carrier()}
    groups.update({k:2 for k in ['adapter','hi','lo','body']})
    fixed={k:t for k,t in v.items() if groups.get(k,-1)<0 and k not in held}
    b={k:dims(q)for k,q in fixed.items()}
    logs=[];pairs=[]
    for n,(x,z)in enumerate([(150,495),(150,496),(150,500),(150,506),(150,515),(150,550),(150,620),(275,700),(420,780),(437,780),(439,780),(442,780),(445,780)]):
        wall={}if x<400 else {'host':box(464,-343,700,22,160,160).cut(box(460,-267.5,778.5,15,9,3))}
        g=joints(x-13,z+30,-90,174)
        s=(x-150,0,z-495)
        payload={k:t.translate(s)for k,t in held.items()}
        for gap,lift in ([(30,0),(31,0),(34,0),(40,0),(40,12),(40,32),(40,48)] if n in [0,12] else [(30,0)]):
            a=joints(x-13,z+30+lift,-90,174)
            assert a
            gripper={k:move(t,0,pivot(a)[2],-90)for k,t in revised_palm(gap,'usb').items()}
            q=payload|wall|gripper
            links={k:transform(k,v[k],a)for k in ['G28_U_channel','G28_F_yoke','G28_E_gauge','G28_W_gauge','G28_P_output','G23_bridge','trim_forearm','V25_dist_shell','V25_prox_shell','cuff']}
            qq=q|links
            bq=b|{k:dims(t)for k,t in qq.items()}
            journal=f'{n}_{gap}_{lift}'
            clashes=[]
            for k,t in qq.items():
                for j,r in (fixed|qq).items():
                    if j in qq and j<=k or j=='G28_S_gauge' and k in links:continue
                    if k in links and j in links:continue
                    if not bb(bq[k],bq[j]):continue
                    vol=intersect(t,r)
                    if vol>1e-4:clashes.append(k+'~'+j)
                    pairs.append(dict(pose=journal,key=k,target=j,volume=vol))
            logs.append(dict(pose=journal,x=x,z=z,gap=gap,lift=lift,A=a[0],E=a[1]-a[0],W=a[2]-a[1],count=len(clashes),hits=' '.join(clashes)))
            print(journal,clashes,flush=True)
            if n in (0,12) and gap==30:
                extras={k:v[k]for k in ('H27_nest','H27_key','S25_park_pin')}if n==0 else {}
                assembly('dock_'+str(n),qq|extras)
    save('dock',logs);save('dock_conflicts',pairs)
    plugs=[]
    drive=reserve()
    old=('K29_','G25_','G30_')
    for k,s in drive.items():
        if not k.endswith('_plug_path'):continue
        for y_min in [127,151,153,157]:
            # Clearance required from possible right-angle connector at top of housing. No connector is qualified.
            t=box(133 if k[0]=='F' else -199,y_min if k[1]=='L' else -226,147,50,226-y_min,43)
            vol={}
            for j,w in fixed.items():
                if j.startswith(old)or not bb(dims(t),b[j]):continue
                u=intersect(t,w)
                if u>1e-5:vol[j]=u
            plugs.append(dict(part=k,minY=y_min,maxY=226,full_width=226-y_min,cap_allowance=y_min-151,mm3=sum(vol.values()),hits=' '.join(vol)))
    save('plug_window',plugs)
if __name__=='__main__':run()
