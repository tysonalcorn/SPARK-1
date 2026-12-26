"""One hypothetical superstructure gauge, no motor, base part, rated hole pattern or supported load."""
from envelope import *
def cut(p):
    s,h,g=setup(p,45)
    mount=reserve()['pad']
    repl={};bolts={};drivers={}
    def tube(x,y,z,Z,d):return cq.Solid.makeCylinder(d/2,Z-z,(x,y,z))
    for k in s:
        (x,y)=np.round((bb(p[k])[:2]+bb(p[k])[3:5])*.5,3)
        shifted=p[k].translate((0,0,45)).intersect(box(-90,90,-155,155,424,865))
        repl[k]=shifted.cut(tube(x,y,423,442,5)).Solids()[0]
        mount=mount.cut(tube(x,y,409,425,5.6)).cut(tube(x,y,410,417,10))
        bolts[k+'_end']=tube(x,y,412,417,8.5).fuse(tube(x,y,417,437,5)).Solids()[0]
        drivers[k+'_access']=tube(x,y,320,412,7.5)
    fixture=repl|{'adapter':mount.Solids()[0]}|bolts
    assert len(fixture)==9
    return fixture,h|g,drivers
records=[];states=[];seat=[];root=[]
def rail(y):
    return {'bit '+str((x,i)):cq.Solid.makeCylinder(12,175,(x,i,424)) for x in (-140,140)for i in (-y,0,y)}
for side,p in [('front',a),('back',b)]:
    fixture,kept,drivers=cut(p)
    deck={'deck':reserve()['deck']}
    test('shifted seats',side,fixture,kept|fixture|deck,records)
    test('underside before',side,drivers,kept|fixture,records)
    test('underside after',side,drivers,kept|fixture|deck,records)
    for y in (65,78,92,104,120):
        for early in (True,False):
            t={k:v for k,v in kept.items()if k.startswith(('rib_','beam_'))}if early else kept
            test('early' if early else 'late',side+' '+str(y),rail(y),t|fixture|deck,records)
    # Lower-end alignment, post at 424 versus axial seats at z432. Clockwise mount plane trim only.
    for k,v in fixture.items():
        assert v.isValid() and len(v.Solids())==1
        if k in p:
            score=round(v.Volume()*.00270,5)
            root.append(dict(side=side,id=k,mass_g=score,old_g=round(p[k].Volume()*.00270,5),length_mm=441))
    for reach,y in product((180,360,600),(78,104)):
        probes={k:cq.Solid.makeCylinder(12,reach,(v.Center().x,v.Center().y,430))for k,v in rail(y).items()}
        for ang in (-2,0,2):
            test('inclination',side+' '+str((reach,y,ang)),{k:v.rotate((v.Center().x,v.Center().y,424),(v.Center().x+1,v.Center().y,424),ang)for k,v in probes.items()},kept|fixture,states)
    test('tilt controls',side,{k:v.rotate((v.Center().x,v.Center().y,424),(v.Center().x+1,v.Center().y,424),2) for k,v in rail(78).items()},fixture,records)
# Positive stop fit per original S42, no tolerance inferred. Driver envelopes are independent reservations.
z=list(fixture.values())
with zipfile.ZipFile(R/'Envelope.zip','w')as out:
    import tempfile
    with tempfile.TemporaryDirectory()as d:
        m=cq.Compound.makeCompound(z)
        for fmt in ('step','brep'):
            path=Path(d)/('assembly.'+fmt)
            (m.exportStep if fmt=='step'else m.exportBrep)(str(path))
            out.writestr(zipfile.ZipInfo(path.name,(2026,1,1,0,0,0)),path.read_bytes(),compress_type=zipfile.ZIP_DEFLATED)
save('adapter',[dict(index=i,id=k,volume=q.Volume(),bounds=' '.join(f'{v:.6f}'for v in bb(q)),g=q.Volume()*(.00785 if k.endswith('_end')else .00270))for i,(k,q)in enumerate(fixture.items(),1)])
save('plate-access',records);save('angle',states);save('post-mass',root)
print('review',len(records),len(states),len(z))
