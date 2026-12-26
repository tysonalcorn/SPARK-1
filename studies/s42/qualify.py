"""Check CAD exchange, fabrication dependency and local fit without implying a machining release."""
from model import *
res=[]
for model in ('corner','local','back','front','front-dogs','back-dogs'):
    x=readin(D/(model+'.csv'),D/(model+'.zip'))
    with tempfile.TemporaryDirectory()as tmp:
        file=Path(tmp)/'data.step'
        file.write_bytes(zipfile.ZipFile(D/(model+'.zip')).read('assembly.step'))
        ps=cq.importers.importStep(str(file)).val().Solids()
        for (k,v),e in zip(x.items(),ps,strict=True):
            delta=max(abs(bb(v)-bb(e)))
            dv=abs(v.Volume()-e.Volume())
            assert v.isValid() and e.isValid() and delta<.01 and dv<.1,(model,k,delta,dv)
            res.append(dict(model=model,id=k,mm_max=round(delta,7),volume_discrepancy=round(dv,7),valid=1,release=0))
    print(model,len(ps),flush=True)
save('exchange',res)
a=[]
p={k:v for k,v in base.items()if group[k]in ('frame','bracket','carrier')}
for k,v in p.items():
    if k.endswith('_gusset'):
        tag=k[:-7]
        loc=place(tag)
        # Diagonal insertion with rail nuts in the slots and both screw shanks absent.
        bare={n:w for n,w in p.items() if n!=k and not (n.startswith(tag+'_') and n.endswith('M5'))}
        for motion in (.2,1,2.1,6,15):
            test(a,'angle entry',k+' '+str(motion),envelope().translate((0,motion,motion)).moved(loc),bare)
        for label in ('wall','rail'):
            tool=cyl(0,10.65,5.64,38.64,4.8)
            test(a,'driver on open core',k+label,(tool if label=='rail'else rotfloor(tool)).moved(loc),p)
    if k.startswith('F39_railbolt'):
        y=bb(v)[1]+4.375
        probe=rod((-154,y,415),(1,0,0),10,180.9)
        test(a,'early lug',k,probe,{n:w for n,w in p.items() if not n.startswith(('rib_-1_415','rib_415_-1_'))})
        test(a,'late lug',k,probe,p)
    if k.startswith('F39_tnut'):
        # Exit along an unoccupied slot is a travel hazard, even if the end cannot pass a post.
        y0=bb(v)[1]+4.5
        for goal in [0,95*np.sign(y0),110*np.sign(y0)]:
            test(a,'loose nut travel',k+' '+str(goal),v.translate((0,goal-y0,0)),{n:w for n,w in p.items()if n!=k})
save('production-order',a)
for key in sorted(set(r['stage']for r in a)):print(key,sum(r['stage']==key for r in a),sum(r['hits']>0 for r in a if r['stage']==key))

