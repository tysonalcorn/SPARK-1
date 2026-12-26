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
    foot=box(138.5,-269,502.5,23,12,12.5)
    handle=box(137,-275,515,26,24,20)
    # Positive dual shoulder seats each enter a 26 mm gap and leave through a 36 mm gap
    return foot.fuse(handle,box(134,-278,511,32,30,4),box(134,-278,535,32,30,4)).clean()
def revised_palm(opening,mode):
    hand=palm(opening)|{'adapter':bracket()}
    if mode=='usb':
        # Full width thin contact pad at X=165..183, 2 mm additional inward protrusion each side.
        for key,sg in [('lo',-1),('hi',1)]:
            pad=box(165,-276,opening/2-2 if sg>0 else -opening/2,18,26,2)
            # continuous backing across cable slot on this dedicated insert
            hand[key]=hand[key].fuse(pad,box(164,-268.5,opening/2 if sg>0 else -opening/2-8,19,11,8)).clean()
    return hand
def main():
    v=body44()
    print('S44 new',len(v),flush=True)
    d={k:dims(t)for k,t in v.items()}
    probes=[]
    def check(label,key,s,others,bounds,log=True):
        b=dims(s);hits=[]
        for j,q in others.items():
            if not bb(b,bounds[j]):continue
            overlap=intersect(s,q)
            if log:probes.append(dict(name=label,moving=key,against=j,mm3=overlap))
            if overlap>1e-4:hits.append(j)
        return hits
    for k in ('S9_cap0','S9_cap1','D24_exclusion','TR_pan','B60_volume'):print(k,d.get(k),flush=True)
    vehicle_rest={k:t for k,t in v.items()if not k.startswith(('G25_','G30_','K29_'))}
    for dx,dy in [(0,0),(-20,0),(0,-15)]:
        for k,s in reserve().items():
            t=s.translate((dx if k[0]=='F'else 0,dy*(1 if k[1]=='L' else -1)if 'plug' in k else 0,0))
            tag='front'+str(dx)+'_plug'+str(dy)
            hits=check(tag,k,t,vehicle_rest,d)
            if hits:print(tag,k,hits[:10])
    for offset in [0,30,50]:
        t=bay()['N20'].translate((offset,0,0))
        print('pack offset',offset,check('N20','shift'+str(offset),t,vehicle_rest,d))
    for k in ['trim_forearm','bezel_bar_115','bezel_bar_223','trim_tray','G28_F_yoke','G28_U_channel','cuff','cuff_trim','cuff_line']:
        check('trim',k,v[k],{j:w for j,w in v.items()if j!=k},d)
    print('integrated fit conflicts',[(r['moving'],r['against'])for r in probes if r['name']=='trim' and r['mm3']>1e-4],flush=True)
    save('combined',probes)
    probes.clear()
    fixed={k:t for k,t in v.items()if groups.get(k,-1)<0}
    for k in ['S25_sleeve','S25_dummy']:del fixed[k]
    check('dock','T',carrier(),fixed,d)
    checks=[]
    for mode,centers in [('tray',[(265,516),(265,551),(265,601),(325,660),(385,730),(420,790),(475,836)]),('usb',[(150,495),(150,550),(150,620),(275,700),(420,780),(437,780),(445,780)])]:
        for n,(x,z) in enumerate(centers):
            dz=30 if mode=='usb' else 7
            label=mode+str(n)
            a=joints(x,z+dz,-90,174)
            if not a:print('unreachable',label,flush=True);continue
            shift=(x-150,0,z-495)
            parts=({'T':carrier().translate(shift)}|{k:v[k].translate(shift) for k in ['S25_sleeve','S25_dummy']}) if mode=='usb' else gauge(label)
            wall={} if mode!='usb' or n<4 else {'host':box(464,-343,700,22,160,160).cut(box(460,-267.5,778.5,15,9,3))}
            for opening in ([30,40]if mode=='usb'and n in (0,6)else [30]if mode=='usb'else [32,42]if n in (0,6)else [32]):
                hand={k:move(t,0,pivot(a)[2],-90)for k,t in revised_palm(opening,mode).items()}
                q=hand|parts|wall
                ix=label+'-'+str(opening)
                fixedq=fixed|q
                bq=d|{j:dims(s)for j,s in q.items()}
                hits=[]
                for k,s in q.items():
                    for j in check(ix,k,s,{j:w for j,w in fixedq.items()if j!=k and (j not in q or j>k)},bq):hits.append(k+'~'+j)
                # Check central moving links and trim against retained fixed surfaces.
                links={k:transform(k,v[k],a)for k in ['G28_U_channel','G28_F_yoke','G28_E_gauge','G28_W_gauge','G28_P_output','G23_bridge','trim_forearm','V25_dist_shell','V25_prox_shell','cuff']}
                for k,s in links.items():
                    for j in check(ix,k,s,{j:w for j,w in fixedq.items()if j!='G28_S_gauge'},bq):hits.append(k+'~'+j)
                checks.append(dict(name=ix,a=a[0],e=a[1]-a[0],w=-90-a[1],hits=len(hits),pairs=' '.join(hits)))
                print(ix,len(hits),hits[:5],flush=True)
                if n in (0,6) and opening<35:
                    extras=({'H27_nest':v['H27_nest'],'H27_key':v['H27_key']}if mode=='usb'else {'TR_pan':v['TR_pan'],'trim_tray':v['trim_tray']})if n==0 else {}
                    assembly('revised_'+label,q|links|extras)
    save('revised',checks)
    save('revised_contacts',probes)
if __name__=='__main__':main()
