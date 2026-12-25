"""Lower-cost parked variant. Positive rigid restraints. No motion."""
from head import *

def sunk(d,l,sg,x,y,z):
    key,depth={4:(2.5,1.8),5:(3.,2.3)}[d]
    blank=cq.Solid.makeCone(d,d/2,d/2).fuse(cz(d/2,d/2,l))
    blank=blank.cut(mount.hexagon(key,depth+.02).translate((0,0,-.02)))
    if sg<0:blank=blank.rotate((0,0,0),(1,0,0),180)
    return one(blank.translate((x,y,z)).clean())

def lean(old):
    revised={}
    tools={}
    records=[]
    def add(k,q,wage,removed,owner):
        q=one(q.clean())
        revised[k]=(q,owner,'|'.join(removed))
        records.append(dict(id=k,group=owner,drop='|'.join(removed),g=round(q.Volume()*wage/1000,6),
                       bounds=' '.join(f'{v:.5f}'for v in bb(q)),volume=round(q.Volume(),6)))
    for a in (-1,1):
        for c in (-1,1):
            x,y=a*76,c*111
            s=f'_{a}_{c}'
            member=box(*sorted([a*69.30,a*82]),y-6.35,y+6.35,883,980.7)
            for z in [900,954]:member=member.cut(cx(1.5,*sorted([a*71,a*83]),z,y))
            member=member.cut(cz(2.5,882,895,x,y)).cut(cz(2,968.7,982,x,y))
            add('H12_bar'+s,member,2.7,['B2_lower'+s,'B2_upper'+s]+['B2_splice'+s+'_'+u for u in ['924','936']],'strut')
            add('H12_top'+s,sunk(4,12,-1,x,y,984.7),7.85,['B2_crown'+s],'top')
            add('H12_foot'+s,sunk(5,16,1,x,y,875.4),7.85,['B2_anchor'+s],'foot')
            tools['H12_top'+s]=cz(2.1,984.71,1105,x,y)
            tools['H12_foot'+s]=cz(2.5,740,875.39,x,y)
    for k in old:
        if k.startswith('L_seat__'):
            s=k.split('__')[1]
            x,y,z=old[k].Center().toTuple()
            key='H12_M3_'+s
            add(key,mount.screw(3,10,(x,y,980.7),0),7.85,[k,'Q12_M3x12_'+s],'cap')
            tools[key]=cz(1.9,875,977.69,x,y)
    return revised,tools,records

def parked(p):
    with zipfile.ZipFile(OUT/'stays.zip')as z:
        ss=solids(z,'parts')
        index=rows(OUT/'stays.csv')
        items=check_native(index,ss,'bounds')
    drop={item for r in index for item in r['drop'].split('|')}
    assert len(items)==28 and len(drop)==56 and drop<=p.keys()
    return {k:q for k,q in p.items()if k not in drop}|items,items

def main():
    old,weights=load_head()
    changes,t,reg=lean(old)
    mount.pack(changes,OUT/'stays.zip')
    emit(OUT/'stays.csv',reg)
    p,new=parked(old)
    scene=Scene(p)
    obs=[]
    def inspect(stage,k,u,ignore=()):
        hits=scene.check(u,set(ignore)|{k})
        obs.append(dict(stage=stage,id=k,hits=len(hits),mm3=round(sum(hits.values()),5),ids=' '.join(sorted(hits))))
        if hits:print('hit',stage,k,hits)
    for k,q in new.items():inspect('body',k,q)
    for k,q in t.items():
        inspect('late',k,q)
        if '_top'in k:
            omit={a for a in p if a.startswith(('H9_panel_','C7_blind_panel'))}
        elif '_foot'in k:
            omit={'K10_rail_-1','K10_rail_1'}
        else:omit={a for a in p if a.startswith(('G2_','N9_'))}
        inspect('pre',k,q,omit)
    for r in reg:
        k=r['id']
        if r['group']=='cap':
            x,y=new[k].Center().toTuple()[:2]
            inspect('max_head',k,cz(2.84,977.7,980.7,x,y))
    emit(OUT/'fit.csv',obs)
    print('trial old',sum(weights[n]for n in old if n not in p),'trial new',sum(d['g'] for d in reg))

    plate=p['L_crown_plate']
    witnesses=[]
    for k,q in new.items():
        if '_bar'in k:
            for flag,target,direction in [('top',plate,1),('base',p['L_base'],-1)]:
                band=overlap(q.translate((0,0,direction*.10)),target)
                witnesses.append(dict(station=k,band=flag,area_mm2=round(band*10,5)))
        if '_M3'in k:
            x,y=q.Center().toTuple()[:2]
            r=cz(2.66,980.7,980.8,x,y).cut(cz(1.75,980,981,x,y))
            a=overlap(r,plate)*10
            witnesses.append(dict(station=k,band='min_cap',area_mm2=round(a,5)))
    emit(OUT/'lands.csv',witnesses)
    for k in ['top','base','min_cap']:print(k,min(x['area_mm2']for x in witnesses if x['band']==k))
if __name__=='__main__':main()
