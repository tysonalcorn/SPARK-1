"""The front and rear interfaces are mutually exclusive. Catch probes show contact only."""
from bed import *
f=frame()
p=readin(D/'tower.csv',D/'tower.zip')
u=readin(D/'bed.csv',D/'bed.zip')
fixture={k:v for k,v in u.items()if k not in f}
q={}
for k,v in p.items():
    if (k.startswith('spacer_nut')and 'rear' in k)or k.startswith('F39_tnut'):q[k]=v
assert len(q)==18
log=[]
for i,(k,v) in enumerate(q.items()):
    test(log,'reserved end-slide, uninstalled',k,v,u|dict(list(q.items())[:i]))
    # Slot envelope starts clear of the free end. No other post, no already fitted hardware.
    x,y,z,X,Y,Z=bb(v)
    if k.startswith('F39_tnut'):
        test(log,'loose rail feed',k,box(x,-130,z,X,Y,Z),{'rear rib':f['rib_-1_415']})
    else:test(log,'loose post feed',k,box(x,y,z,X,Y,880),{'post':f['post-1_'+str(int(np.sign(y)))]})
for k,v in p.items():
    if (k.startswith(('J11_S','Fit_IO14','tab_','T9_','spacer_M5','stop_'))and bb(v)[0]<-1):
        test(log,'late skin on horizontal jig, prohibited',k,v,fixture)
for k in f:
    if not k.endswith('_gusset'):continue
    loc=place(k[:-7])
    for side in ('rail','wall'):
        for typ,d,offset,L in [('bit',4.8,5.64,33),('extension',12,28,50)]:
            v=cyl(0,10.65,offset,offset+L,d)
            test(log,'early on supported loose ladder '+typ,k+' '+side,(v if side=='rail'else rotfloor(v)).moved(loc),f)
            test(log,'late on jig '+typ,k+' '+side,(v if side=='rail'else rotfloor(v)).moved(loc),u)
save('options',log)
for st in sorted(set(x['stage'] for x in log)):print(st,sum(r['stage']==st for r in log),sum(r['hits']>0 for r in log if r['stage']==st))
# Lose one primary line, rotate whole rigid ladder toward remaining secondary. Ignore joint movement.
out=[]
for gone,pivot,catch in [(285,790,261),(790,285,812)]:
    env={k:v for k,v in fixture.items() if 'P'+str(gone) not in k}
    for gap in [1.8,1.95,2.0,2.05,2.3,3]:
        axis=pivot+9.525*np.sign(catch-pivot)
        a=math.degrees(math.asin(gap/(axis-catch)))
        for k,v in f.items():
            if not k.startswith('post'):continue
            # Active right-hand about world Y. Use the actual loaded edge of the surviving flat support.
            test(out,f'loss {gone}, gap {gap}',k,v.rotate((-72,0,axis),(-72,1,axis),a),env)
save('rock',out)
# Local substitute for a three point anchor fit study before support capacity
rows=[]
for arm,alpha,offset in product([130],[0,.025,.05,.075,.10],[0,.05,.10]):
    error=2*math.sqrt(2)*arm*math.sin(math.radians(alpha)/2)+offset
    rows.append(dict(yaw_degrees=alpha,translation=offset,resultant_mm=round(error,5),straight_margin_mm=round(.25-error,5),floating_margin_mm=round(.5-error,5),release=0))
save('table-datum',rows)

