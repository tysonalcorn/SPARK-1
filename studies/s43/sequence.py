"""Independent assembly stages on a shared comparison plate. Tool cylinders are envelopes."""
from coupons import *
from render import draw
def tint(k):
    if k=='bed':return 0xc7d2d7
    if k in ['railA','railB','sample230']:return 0x486382
    if k in ['boltA','boltB']or 'M3'in k:return 0xff8724
    if k=='angle'or k.startswith('tab'):return 0x009d90
    if k=='section_96':return 0xf5e9cf
    if 'keeper'in k:return 0x2d4050
    return 0x809bb0
o=[]
for field in ('corner43','panel43','neck-detail'):
    z=D/(field+'.zip')
    with tempfile.TemporaryDirectory() as t:
        f=Path(t)/'q.step';f.write_bytes(zipfile.ZipFile(z).read('assembly.step'))
        q=cq.importers.importStep(str(f)).val().Solids()
        b=data(z,'assembly')
        for v,u in zip(q,b,strict=True):assert v.isValid()and u.isValid()and abs(v.Volume()-u.Volume())<.1 and max(abs(bb(v)-bb(u)))<.005
        print(field,len(q),flush=True)
    if field=='neck-detail':continue
    p=readin(D/(field+'.csv'),z);del p['clear_guard']
    c=field=='corner43'
    h={k:v for k,v in p.items()if k.startswith(('rail','bolt','washer','keeper','bed','sample'))and k not in ('boltA','boltB')}
    for j,(x,y) in enumerate(AA+(BB if c else [])):
        test(o,field+' early retainer',str(j),cyl(x,y,22.36,150,19.5),{k:v for k,v in h.items()if k not in (f'keeper{j}',f'bolt{j}')})
        test(o,field+' bottom recess',str(j),cyl(x,y,-105,-6.36,6),h)
    if c:
        a={k:v for k,v in p.items()if k!='boltB'}
        for d0 in [4.65,10]:
            test(o,'drive A before B',str(d0),rod((30,29.51,10),(0,1,0),d0,185),a)
            test(o,'drive B last',str(d0),rod((29.51,38,10),(1,0,0),d0,185),p)
        # seat B from the side after A is in position
        for i in [0,.25,1,3,5,10,16,25,50,90]:
            test(o,'B in after A',str(i),p['boltB'].translate((i,0,0)),a)
        # A must be seated loose before introducing the bracket. Test screw A in isolation first.
        for i in [0,.25,1,3,5,10,16,25,50,90]:
            test(o,'A in before B',str(i),p['boltA'].translate((0,i,0)),{k:v for k,v in a.items()if k!='boltA'})
        draw(p,[1,.85,1.5],[28,33,9],9,1090,710,tint).save(D/'joint.png')
        draw(p,[.35,-.85,1.7],[115,125,5],2.15,1050,820,tint).save(D/'plate.png')
    else:
        draw(p,[.18,-1,.8],[115,10,25],4,1140,540,tint).save(D/'panel.png')
    # Include reverse translations, independent loss of each one pin position, loaded member only.
    for k in (['railA','railB']if c else ['sample230']):
        for miss in [0,1,2,3]:
            tar={n:v for n,v in h.items()if n.startswith(('bolt','washer'))and n[-1].isdigit() and int(n[-1])%3!=miss}
            for j in [0,1]:
                for d0 in [-.8,.8]:
                    delta=[0.,0.,0.];delta[j]=d0
                    test(o,f'pin {k} loss{miss} axis{j}',str(d0),p[k].translate(tuple(delta)),tar)
            test(o,f'pin {k} loss{miss} axis2','up',p[k].translate((0,0,.85)),tar)
save('sequence',o)
print('unblocked translation',len([r for r in o if r['stage'].startswith('pin ')and not r['hits']]))
for r in o:
    if not r['stage'].startswith('pin ')and r['hits']: print(r)

