# SPDX-License-Identifier: MIT
"""Receiver-side positive metal retention. Whole assembly checked separately."""
from core import *
def stock():
    path=src/'SPARK-1-G46-frozen.zip'
    assert sha256(path.read_bytes()).hexdigest()=='58b40cb753494d4b8cce69b0f10ccc24ce212d967f26e827e07586203b6ed4b3'
    z=zipfile.ZipFile(path)
    order=read(z.read('studies/g46/results/gear.csv'))
    ss=cq.Shape.importBrep(io.BytesIO(z.read('studies/g46/results/gear.brep'))).Solids()
    return dict(zip([r['id']for r in order],ss,strict=True))
def build():
    gear=stock()
    items={};mass=[];keys={};scenarios=[];check=[]
    for tag,s in [('L',1),('R',-1)]:
        side=lambda t:flip(t,s)
        name=tag+'backup_'
        x=25.2;z=42
        cheek=side(gear[tag+'wall'])
        oldbody=side(gear[name+'stub'])
        stub=oldbody.fuse(cy(x,125.2,z,26,12)).clean().cut(cy(x,114,z,6,75))
        plate=cq.Workplane(obj=cub(x-20,x+20,109.2,115.2,z-26,z+26)).edges('|Y').fillet(6).val().cut(cy(x,108,z,6.6,8))
        def insert(k,q,mat='steel'):
            b=side(q)
            items[k]=b
            for sign,obj in [(1,b)]+([(-1,gear[k])] if k in gear else []):
                cp=obj.Center()
                mass.append(dict(id=k,sgn=sign,kg=sign*obj.Volume()*(2.7 if mat=='Al'else 7.85)*1e-6,x=cp.x,y=cp.y,z=cp.z))
        for a in [22,62]:
            plate=plate.cut(cy(x,108,a,3.3,8))
            cheek=cheek.cut(cy(x,114,a,3.3,13))
            stub=stub.cut(cy(x,124,a,3,12))
            insert(name+'M6_'+str(a),bolt(x,-109.2,a,3,25,6,5,5).mirror('XZ'))
            keys[name+'key'+str(a)]=side(cy(x,-35,a,3.05,138.2))
        insert(name+'inboard',bolt(x,-109.2,42,6,30,12,9,10).mirror('XZ'))
        insert(name+'stub',stub);insert(name+'plate',plate)
        insert(tag+'wall',cheek,'Al')
        keys[name+'key12']=side(cy(x,-41,42,5.85,138.2))
        # Geometric withdrawal witnesses at centered position and nominal play.
        oldbolt=side(gear[name+'inboard'])
        for dx in [0,.15]:
            for dy in [0,.05,.2,1,4,6,10,16]:
                shift=lambda q:q.translate((dx,dy,0))
                scenarios.append(dict(side=tag,offset=dx,pull=dy,old_head=intersect(shift(oldbolt),cheek),
                    bridge=intersect(shift(plate),cheek),stub_only=intersect(shift(stub),cheek)))
    assembly('keeper',items);assembly('keeper_keys',keys,False)
    save('pin_mass',mass);save('witness',scenarios)
    compare('captured',items,{k:t for k,t in gear.items()if k not in items},check,True)
    compare('bench',keys,gear|items,check)
    save('keeper_fit',check)
    print(sum(r['kg']for r in mass))
if __name__=='__main__':build()
