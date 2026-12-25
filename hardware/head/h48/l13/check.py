"""Pinned body replay and staged mechanism checks. Rigid nominal geometry only."""
from core import *
def loadnew():
    with zipfile.ZipFile(DOUT/'core.zip')as z:
        serial=rows(DOUT/'new.csv')
        assert [r['id']for r in serial]==z.read('parts.txt').decode().splitlines()
        parts=check_native(serial,solids(z,'parts'),'bounds')
    with zipfile.ZipFile(DOUT/'tools.zip')as z:
        tools=dict(zip(z.read('parts.txt').decode().splitlines(),solids(z,'parts'),strict=True))
    return parts,tools
def loadall(path):
    p,b=base36(path)
    h,t=loadnew()
    roles={r['id']:r['action']for r in rows(DOUT/'old.csv')}
    assert set(roles)<=p.keys()
    discard={k for k,r in roles.items()if r=='remove'}|{k for k in p if k.startswith('U24_neck')}
    assert len(discard)==158
    scene={k:q for k,q in p.items()if k not in discard}|h
    groups={k:v for k,v in roles.items()if v!='remove'}|{r['id']:r['group']for r in rows(DOUT/'new.csv')}
    return scene,b|{k:bb(q)for k,q in h.items()},groups,h,t
def check(path):
    p,b,g,h,t=loadall(path)
    s=Scene(p,b)
    print('model',len(p),'upper',len(g),'new',len(h),'tools',len(t))
    def examine(scene,lab,k,q):
        contact=scene.check(q,{k})
        if contact:print(lab,k,contact)
        return dict(stage=lab,id=k,hits=len(contact),names=' '.join(sorted(contact)),vol=round(sum(contact.values()),5))
    fit=[examine(s,'whole',k,q)for k,q in h.items()]
    emit(DOUT/'installed.csv',fit)
    tasks=[]
    for group,prefix,stages in [
         ('motor','input_',{'fixed'}),('stage','case_',{'fixed'}),('sleeve','socket_',{'fixed','stator'}),
         ('base','rib_',{'fixed','stator'}),('top','output_',{'fixed','stator','rotating'}),
         ('hold','park_',{'fixed','stator','rotating','park'}),('skin','cover_',{'fixed','stator'})]:
        inventory={k:q for k,q in p.items()if (g.get(k)in stages or group in ('base','top','hold','skin')and k not in g)
                and (group=='skin'or not k.startswith(('U13_skin','U13_cover')))}
        cut=Scene(inventory,b)
        for name,q in t.items():
            if not name.startswith(prefix):continue
            tasks.append(examine(cut,group,name,q))
            tasks.append(examine(s,'late',name,q))
    emit(DOUT/'paths.csv',tasks)
    print('checked installed and tool gauges')
if __name__=='__main__':check(Path(sys.argv[1]))
